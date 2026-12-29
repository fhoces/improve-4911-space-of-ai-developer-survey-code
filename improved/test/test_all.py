"""All checks of the build, on made-up exports only.

1. Seeds 1 to 4 (seed 3 as .csv): run code/run_all.py, compare every count and share with truth.json.
2. Planted errors on seed 1: each must make at least one check fail (or stop the run).
3. Step check on printed values (Figure 2 of the paper): which reading of "agree" the paper uses.

Usage: python3 test/test_all.py   (writes out/checks.txt, out/planted.txt, out/printed-step-check.txt)
"""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "test"))
import make_fake  # noqa: E402

SETTINGS = json.loads((ROOT / "code" / "settings.json").read_text())


def run(code_dir, inputs, settings, out):
    sp = Path(out) / "settings.json"
    Path(out).mkdir(parents=True, exist_ok=True)
    sp.write_text(json.dumps(settings))
    p = subprocess.run([sys.executable, "-I", str(Path(code_dir) / "run_all.py"), str(inputs),
                        "--settings", str(sp), "--out", str(out)], capture_output=True, text=True)
    if p.returncode != 0:
        return None, (p.stderr.strip().splitlines() or ["?"])[-1]
    return json.loads((Path(out) / "result.json").read_text()), None


def compare(res, truth, tag):
    rows = []

    def chk(name, ours, true, tol=1e-9):
        ok = ours is not None and abs(float(ours) - float(true)) <= tol
        rows.append(("passed" if ok else "FAILED", f"{tag}: {name}", ours, true))

    chk("rows", res["rows"], truth["rows"])
    for s in ("Microsoft", "external"):
        chk(f"rows {s}", res["rows_by_sample"].get(s, 0), truth["rows_by_sample"][s])
    chk("answered yes to regular use", res["regular_use_yes"], truth["regular_use_yes"])
    for key, bkey in (("main_productive", "by_sample_main"), ("side_sad", "by_sample_side")):
        label = "MAIN" if key == "main_productive" else "side"
        chk(f"{label} base", res[key]["base"], truth[key]["base"])
        chk(f"{label} agree count", res[key]["agree"], truth[key]["agree"])
        chk(f"{label} share", res[key]["share"], truth[key]["share"])
        for s in ("Microsoft", "external"):
            got = res[key]["by_sample"].get(s, {})
            chk(f"{label} {s} base", got.get("base"), truth[bkey][s]["base"])
            chk(f"{label} {s} share", got.get("share"), truth[bkey][s]["share"])
    return rows


def settings_for(fmt):
    s = copy.deepcopy(SETTINGS)
    for e in s["exports"]:
        e["file"] = e["file"].rsplit(".", 1)[0] + "." + fmt
    return s


def planted_settings():
    base = settings_for("xlsx")
    out = []

    def v(name, **kw):
        s = copy.deepcopy(base)
        s.update(kw)
        out.append((name, s, None))

    v("(a) base = all rows, non-users kept", base="all_rows")
    v("(b) neutral counted as agreement", agree_codes=[3, 4, 5])
    v("(c) top box only", agree_codes=[5])
    rev = {k: 6 - c for k, c in base["scale"].items()}
    v("(d) scale labels mapped in reverse", scale=rev)
    v("(e) Microsoft file only", pooling="Microsoft")
    v("(g) mean of the two samples' shares", pooling="mean_of_samples")
    v("(h) outside sample weighted to half the total", weights={"Microsoft": 1, "external": 1})
    v("(k) base = anyone with an answer (yes not required)", base="answered")
    return out


CODE_MUTATIONS = [
    ("(f) blanks on the item kept in the base as non-agreement",
     "in_base = is_yes & answered", "in_base = is_yes"),
    ("(i) agreement counted outside the base (no-users who answered)",
     '"agree": agree & in_base', '"agree": agree'),
    ("(j) labels not stripped of spaces",
     "s = str(x).strip()", "s = str(x)"),
    ("(l) anything but No counted as a regular user (blank kept)",
     "is_yes = use.map(lambda s: s is not None and s.casefold() in yes)",
     "is_yes = use.map(lambda s: s is None or s.casefold() != 'no')"),
]


def printed_step_check():
    lines = ["Step check on printed values (test only; it checks the reading of choice C2, not our number).",
             "Figure 2, page 5: segments as printed; text of page 5: the 'agree or strongly agree' percents.",
             "dimension\ttext\ttop two (C2)\ttop box\ttop three\tgap top two"]
    gaps = {"top two": [], "top box": [], "top three": []}
    for ln in (ROOT / "test" / "printed_figure2.tsv").read_text().splitlines():
        if ln.startswith("#") or ln.startswith("dimension"):
            continue
        d, nei, ag, sa, txt = ln.split("\t")
        nei, ag, sa, txt = map(int, (nei, ag, sa, txt))
        two, box, three = ag + sa, sa, nei + ag + sa
        gaps["top two"].append(abs(two - txt))
        gaps["top box"].append(abs(box - txt))
        gaps["top three"].append(abs(three - txt))
        lines.append(f"{d}\t{txt}\t{two}\t{box}\t{three}\t{two - txt:+d}")
    worst = {k: max(v) for k, v in gaps.items()}
    ok = worst["top two"] < min(worst["top box"], worst["top three"]) and worst["top two"] <= 2
    lines.append(f"largest gap: top two {worst['top two']}, top box {worst['top box']}, top three {worst['top three']}")
    lines.append(("passed" if ok else "FAILED") + ": the paper's 'agree' reads as Agree plus Strongly agree, the closest reading by far "
                 "(four of five within rounding of the printed segments; for P the printed numbers do not agree)")
    return ok, lines


def main():
    tmp = Path(tempfile.mkdtemp(prefix="t4911-"))
    all_rows = []
    for seed in (1, 2, 3, 4):
        fmt = "csv" if seed == 3 else "xlsx"
        d = tmp / f"seed{seed}"
        truth = make_fake.make(d / "inputs", seed, fmt)
        res, err = run(ROOT / "code", d / "inputs", settings_for(fmt), d / "out")
        if res is None:
            all_rows.append(("FAILED", f"seed {seed}: run stopped: {err}", None, None))
            continue
        all_rows += compare(res, truth, f"seed {seed} ({fmt})")
    n_fail = sum(1 for r in all_rows if r[0] != "passed")
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    (out / "checks.txt").write_text("# Made-up exports only: the numbers below mean nothing about the study.\n" + "".join(f"{a}\t{b}\tours={c}\ttrue={d}\n" for a, b, c, d in all_rows)
                                    + f"# {len(all_rows) - n_fail} of {len(all_rows)} checks passed\n")

    # planted errors on seed 1
    seed1 = tmp / "seed1" / "inputs"
    truth1 = json.loads((seed1 / "truth.json").read_text())
    plines, caught = [], 0
    variants = planted_settings()
    for name, s, _ in variants:
        res, err = run(ROOT / "code", seed1, s, tmp / "planted" / name[:3])
        nf = len(all_rows) if res is None else sum(1 for r in compare(res, truth1, "p") if r[0] != "passed")
        hit = res is None or nf > 0
        caught += hit
        plines.append(f"{'caught' if hit else 'NOT CAUGHT'}\t{name}\t" + (f"run stopped: {err}" if res is None else f"{nf} checks fail"))
    for name, old, new in CODE_MUTATIONS:
        cd = tmp / "mut" / name[:3]
        cd.mkdir(parents=True)
        src = (ROOT / "code" / "run_all.py").read_text()
        assert src.count(old) == 1, f"mutation anchor not found once: {old}"
        (cd / "run_all.py").write_text(src.replace(old, new))
        res, err = run(cd, seed1, settings_for("xlsx"), cd / "out")
        nf = None if res is None else sum(1 for r in compare(res, truth1, "p") if r[0] != "passed")
        hit = res is None or nf > 0
        caught += hit
        plines.append(f"{'caught' if hit else 'NOT CAUGHT'}\t{name}\t" + (f"run stopped: {err}" if res is None else f"{nf} checks fail"))
    total = len(variants) + len(CODE_MUTATIONS)
    plines.append(f"# {caught} of {total} planted errors caught (seed 1)")
    (out / "planted.txt").write_text("\n".join(plines) + "\n")

    ok_p, lines = printed_step_check()
    (out / "printed-step-check.txt").write_text("\n".join(lines) + "\n")

    shutil.rmtree(tmp)
    print(f"checks: {len(all_rows) - n_fail} of {len(all_rows)} passed; planted: {caught} of {total} caught; "
          f"printed step check: {'passed' if ok_p else 'FAILED'}")
    sys.exit(0 if (n_fail == 0 and caught == total and ok_p) else 1)


if __name__ == "__main__":
    main()
