"""Reproduce the human-eval summary from anonymized response CSV files.

Usage:
    python analyze_human_eval_public.py --dir human_responses
"""
import argparse
import json
import pathlib

import numpy as np
import pandas as pd

ARM_MAP = {
    "retry": "retry", "rollback": "rollback",
    "context rewrite": "rewrite", "rewrite": "rewrite",
    "no-treatment": "none", "none": "none",
    "tool-switch": "toolswitch", "toolswitch": "toolswitch",
    "give up": "giveup", "giveup": "giveup",
}


def auc(y, x):
    y = np.asarray(y)
    x = np.asarray(x, float)
    pos, neg = x[y == 1], x[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    return (np.sum(pos[:, None] > neg[None, :]) + 0.5 * np.sum(pos[:, None] == neg[None, :])) / (len(pos) * len(neg))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="human_responses")
    args = ap.parse_args()
    base = pathlib.Path(args.dir)
    case_map = json.loads((base.parent / "case_map.json").read_text(encoding="utf-8"))
    rows = []
    for f in sorted(base.glob("Anonymous_*.csv")):
        df = pd.read_csv(f)
        df = df[df["worth_rescuing_yes_no"].astype(str).str.strip().ne("")].copy()
        if df.empty:
            continue
        df["participant"] = f.stem
        rows.append(df)
    df = pd.concat(rows, ignore_index=True)
    df["actual"] = df["case_id"].map(lambda c: case_map[c]["any_resolved"])
    df["prob"] = pd.to_numeric(df["prob_recovery_0_100"], errors="coerce")
    df["rescue"] = df["worth_rescuing_yes_no"].astype(str).str.lower().map(
        lambda s: 1 if s in {"y", "yes", "1", "true"} else 0)
    df["arm"] = df["first_arm"].astype(str).str.strip().str.lower().map(lambda x: ARM_MAP.get(x, x))

    def arm_ok(row):
        m = case_map[row["case_id"]]
        if row["arm"] == "giveup":
            return int(m["any_resolved"] == 0)
        return int(bool(m.get(row["arm"], 0)))

    df["arm_ok"] = df.apply(arm_ok, axis=1)
    y = df["actual"].to_numpy()
    p = df["prob"].to_numpy()
    r = df["rescue"].to_numpy()
    tp = int(np.nansum((r == 1) & (y == 1)))
    fp = int(np.nansum((r == 1) & (y == 0)))
    fn = int(np.nansum((r == 0) & (y == 1)))
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    out = [
        "# Human evaluation summary",
        "",
        f"- participants: {df.participant.nunique()}",
        f"- judgments: {len(df)}",
        f"- probability AUC: {auc(y, p):.3f}",
        f"- rescue accuracy: {np.nanmean(r == y):.3f}",
        f"- rescue precision: {prec:.3f}",
        f"- rescue recall: {rec:.3f}",
        f"- rescue F1: {f1:.3f}",
        f"- first-arm correctness (all): {df.arm_ok.mean():.3f}",
        f"- first-arm correctness (rescue cases): {df.loc[df.rescue == 1, 'arm_ok'].mean():.3f}",
        f"- rescue cases: {int((df.rescue == 1).sum())}",
        f"- Brier: {np.nanmean((p / 100 - y) ** 2):.3f}",
    ]
    print("\n".join(out))
    (base.parent / "ANALYSIS_REPRODUCED.md").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
