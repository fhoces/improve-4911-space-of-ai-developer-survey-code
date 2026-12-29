"""Made-up Microsoft Forms exports shaped like the survey the paper describes (pages 2 to 3).

Two files: a Microsoft form and an outside form, about 530 rows in all, over 80 percent from Microsoft. Forms
columns in Forms order, answers as text, blanks for questions skipped or branched away. Headers are our own
short names, not the wording of the questionnaire. The true counts and shares are written to truth.json from
the generator's own records, never from the exported files. No printed number of the paper is used here.

Usage: python3 test/make_fake.py <out folder> <seed> [csv]
"""
import datetime as dt
import json
import random
import sys
from pathlib import Path

import pandas as pd

LABELS = ["Strongly disagree", "Disagree", "Neither agree nor disagree", "Agree", "Strongly agree"]
FREQ = ["Daily", "Once or twice a week", "Once or twice a month", "Less than once a month"]
TEAM = ["All", "Most", "Some", "None"]
YEARS = ["0-3 years", "4-6 years", "7+ years"]
COMPANIES = ["Airbnb", "airbnb", "Atlassian", "Charles Schwab", "DoorDash", "Doordash ", "JetBrains", "Meta",
             "Meta Platforms", "Netflix", "Reddit", "Yelp", "", "", "", "n/a"]
SPACE = ["Q_space_S", "Q_space_P", "Q_space_A", "Q_space_C", "Q_space_E"]


def likert(rng, tilt):
    """Draw a code 1..5; tilt moves mass toward agreement."""
    w = [0.02, 0.04, 0.20 - tilt / 2, 0.44, 0.30 + tilt / 2]
    w = [max(x, 0.001) for x in w]
    return rng.choices([1, 2, 3, 4, 5], weights=w)[0]


def make(out, seed, fmt="xlsx"):
    rng = random.Random(seed)
    rng_blank = random.Random(seed * 7919 + 1)  # second check: a few skipped regular-use answers, own stream
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    n_ms = 430 + rng.randint(-8, 8)
    n_ext = 530 - n_ms
    start = dt.datetime(2024, 8, 5, 9, 0)
    truth_rows = []  # the generator's own records
    files = {}
    for sample, n, fname, p_yes, tilt, branched in (
        ("Microsoft", n_ms, "export_microsoft", 0.76, 0.10, True),
        ("external", n_ext, "export_external", 0.72, -0.12, False),  # outside copy of the form had no branching
    ):
        rows = []
        for i in range(n):
            t0 = start + dt.timedelta(minutes=rng.randint(0, 60 * 24 * 26))
            t1 = t0 + dt.timedelta(seconds=rng.randint(180, 900))
            yes = rng.random() < p_yes
            rec = {"sample": sample, "yes": yes, "prod": None, "sad": None}
            r = {"ID": str(i + 1), "Start time": t0.strftime("%m/%d/%y %H:%M:%S"),
                 "Completion time": t1.strftime("%m/%d/%y %H:%M:%S"), "Email": "anonymous", "Name": "",
                 "Q_regular_use": "Yes" if yes else ("" if rng_blank.random() < 0.03 else "No"),
                 "Q_years_experience": rng.choice(YEARS) if rng.random() > 0.03 else ""}
            answers_ai = yes or (not branched and rng.random() < 0.35)
            if yes:
                r["Q_frequency"] = rng.choices(FREQ, weights=[0.62, 0.30, 0.05, 0.03])[0] if rng.random() > 0.05 else ""
            else:
                r["Q_frequency"] = ""
            for c in SPACE:
                r[c] = LABELS[likert(rng, tilt - 0.1) - 1] if answers_ai and rng.random() > 0.02 else ""
            if answers_ai and rng.random() > 0.04:
                p = likert(rng, tilt + (0.05 if yes else -0.25))
                r["Q_ai_more_productive"] = LABELS[p - 1]
                rec["prod"] = p
            else:
                r["Q_ai_more_productive"] = ""
            if answers_ai and rng.random() > 0.05:
                s = likert(rng, tilt - 0.05)
                r["Q_sad_without_ai"] = LABELS[s - 1]
                rec["sad"] = s
            else:
                r["Q_sad_without_ai"] = ""
            r["Q_team_ai_use"] = rng.choice(TEAM) if rng.random() > 0.04 else ""
            r["Q_team_productive"] = LABELS[likert(rng, 0.0) - 1] if rng.random() > 0.04 else ""
            r["Q_open_text"] = rng.choice(["", "", "saves time on boilerplate", "not useful for hard bugs", "mixed"])
            if sample == "external":
                r["Q_company_optional"] = rng.choice(COMPANIES)
            rows.append(r)
            truth_rows.append(rec)
        df = pd.DataFrame(rows)
        # Forms writes the label with its own capitalisation; a few cells carry a trailing space (seen in pasted exports)
        if rng.random() < 0.5:
            idx = df.index[df["Q_ai_more_productive"] != ""][:3]
            df.loc[idx, "Q_ai_more_productive"] = df.loc[idx, "Q_ai_more_productive"] + " "
        path = out / f"{fname}.{fmt}"
        df = df.replace("", None)
        if fmt == "csv":
            df.to_csv(path, index=False)
        else:
            df.to_excel(path, index=False)
        files[sample] = path.name

    # truth from the generator's own records (default switches: yes AND answered; codes 4 and 5; pooled; no weights)
    def tally(recs, key):
        base = [r for r in recs if r["yes"] and r[key] is not None]
        k = sum(1 for r in base if r[key] >= 4)
        return {"base": len(base), "agree": k, "share": 100.0 * k / len(base)}

    truth = {
        "rows": len(truth_rows),
        "rows_by_sample": {s: sum(1 for r in truth_rows if r["sample"] == s) for s in ("Microsoft", "external")},
        "regular_use_yes": sum(1 for r in truth_rows if r["yes"]),
        "main_productive": tally(truth_rows, "prod"),
        "side_sad": tally(truth_rows, "sad"),
        "by_sample_main": {s: tally([r for r in truth_rows if r["sample"] == s], "prod") for s in ("Microsoft", "external")},
        "by_sample_side": {s: tally([r for r in truth_rows if r["sample"] == s], "sad") for s in ("Microsoft", "external")},
        "files": files,
        "seed": seed,
    }
    (out / "truth.json").write_text(json.dumps(truth, indent=2, sort_keys=True) + "\n")
    return truth


if __name__ == "__main__":
    make(sys.argv[1], int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "xlsx")
