"""Share of developers who regularly use AI and agree that AI makes them more productive.

Study: "The SPACE of AI: Real-World Lessons on AI's Impact on Developers" (arXiv 2508.00178, version 1).
Main number: page 4, unnumbered figure (the share of developers who regularly use AI that said AI makes them
more productive). Side number: same figure, the "would be sad" share.

Written by the census project from the paper alone. The authors' survey export is not public; this code has
only been run on made-up exports. Every open choice is a switch in settings.json, with its place in the paper.

Usage: python3 code/run_all.py <inputs folder> [--settings FILE] [--out FOLDER]
"""
import argparse
import json
import math
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def stop(msg):
    sys.exit("STOP: " + msg)


def read_export(path):
    """One Microsoft Forms export: .xlsx (as Forms gives it) or .csv. Every cell kept as text."""
    if not path.exists():
        stop(f"input missing: {path.name}")
    if path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(path, dtype=str)
    elif path.suffix.lower() == ".csv":
        df = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])
    else:
        stop(f"unknown file type: {path.name}")
    return df


def clean(x):
    """Text answer, stripped; a blank cell gives None."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    s = str(x).strip()
    return s if s else None


def load(inputs, cfg):
    frames = []
    for e in cfg["exports"]:
        df = read_export(inputs / e["file"])
        for col in (cfg["id_column"], cfg["regular_use_column"], cfg["item_column"], cfg["side_item_column"]):
            if col not in df.columns:
                stop(f"column '{col}' not in {e['file']}")
        if df[cfg["id_column"]].duplicated().any():
            stop(f"repeated ID in {e['file']} (choice C6: no de-duplication rule in the paper)")
        df = df.assign(_sample=e["sample"], _file=e["file"])
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def code_item(series, cfg, name):
    """Text label of the 5-point scale to its code (1 = strongly disagree ... 5 = strongly agree)."""
    scale = {k.strip().casefold(): v for k, v in cfg["scale"].items()}
    out = []
    for raw in series:
        s = clean(raw)
        if s is None:
            out.append(None)
            continue
        key = s.casefold()
        if key not in scale:
            stop(f"answer '{s}' of {name} is not on the scale in settings")
        out.append(scale[key])
    return pd.Series(out, index=series.index, dtype="object")


def share_for(df, item_col, cfg):
    yes = {y.strip().casefold() for y in cfg["regular_use_yes"]}
    use = df[cfg["regular_use_column"]].map(clean)
    is_yes = use.map(lambda s: s is not None and s.casefold() in yes)
    codes = code_item(df[item_col], cfg, item_col)
    answered = codes.map(lambda c: c is not None)
    agree = codes.map(lambda c: c is not None and c in set(cfg["agree_codes"]))

    base_rule = cfg["base"]
    if base_rule == "yes_and_answered":
        in_base = is_yes & answered
    elif base_rule == "answered":
        in_base = answered
    elif base_rule == "all_rows":
        in_base = pd.Series(True, index=df.index)
    else:
        stop(f"unknown base rule {base_rule}")

    d = pd.DataFrame({"sample": df["_sample"], "in_base": in_base, "agree": agree & in_base})
    by = {}
    for s, g in d.groupby("sample", sort=True):
        n = int(g["in_base"].sum())
        k = int(g["agree"].sum())
        by[s] = {"base": n, "agree": k, "share": 100.0 * k / n if n else None}

    pooling = cfg["pooling"]
    weights = cfg["weights"]
    if pooling in by:  # one sample only
        res = dict(by[pooling])
    elif pooling == "pooled":
        if weights == "none":
            n = sum(v["base"] for v in by.values())
            k = sum(v["agree"] for v in by.values())
            res = {"base": n, "agree": k, "share": 100.0 * k / n if n else None}
        else:  # weights: target share of the total for each sample
            tot = sum(weights.values())
            res = {"base": sum(v["base"] for v in by.values()), "agree": None,
                   "share": sum(weights[s] / tot * by[s]["share"] for s in by)}
    elif pooling == "mean_of_samples":
        res = {"base": sum(v["base"] for v in by.values()), "agree": None,
               "share": sum(v["share"] for v in by.values()) / len(by)}
    else:
        stop(f"unknown pooling {pooling}")
    res["by_sample"] = by
    return res, is_yes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--settings", default=str(HERE / "settings.json"))
    ap.add_argument("--out", default=str(HERE.parent / "out"))
    a = ap.parse_args()
    inputs = Path(a.inputs)
    if not inputs.is_dir():
        stop(f"inputs folder missing: {inputs}")
    cfg = json.loads(Path(a.settings).read_text())
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    df = load(inputs, cfg)
    main_res, is_yes = share_for(df, cfg["item_column"], cfg)
    side_res, _ = share_for(df, cfg["side_item_column"], cfg)
    result = {
        "rows": int(len(df)),
        "rows_by_sample": {s: int(n) for s, n in df["_sample"].value_counts().sort_index().items()},
        "regular_use_yes": int(is_yes.sum()),
        "main_productive": main_res,
        "side_sad": side_res,
        "settings": {k: v for k, v in cfg.items() if not k.startswith("_")},
    }
    (out / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    lines = [
        "Run on the export(s) in the inputs folder. Made-up exports give made-up numbers that mean nothing about the study.",
        f"rows: {result['rows']}  by sample: {result['rows_by_sample']}",
        f"answered yes to regular use: {result['regular_use_yes']}",
        f"main share (agree that AI makes them more productive), base {main_res['base']}: {main_res['share']:.2f}",
        f"side share (would be sad without AI), base {side_res['base']}: {side_res['share']:.2f}",
    ]
    (out / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
