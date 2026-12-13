"""Split-half calibration check used in Section 7.

For each model, split the 48 states into two halves, select the arm with the most
resolved states on one half (ties: retry), and count recovered states on the other
half. Reports the average over 5,000 random splits.
"""
import json
import pathlib
import random

BASE = pathlib.Path(__file__).resolve().parents[1] / "04_runs" / "d1_40"
IDS = json.loads((pathlib.Path(__file__).resolve().parents[1] / "_research" / "d1_48_ids.json").read_text(encoding="utf-8"))
ARMS = {
    "Flash": {
        "retry": "retry48_report.json",
        "none": "none48_report.json",
        "rollback": "rollback48_report.json",
        "rewrite": "rewrite48_report.json",
        "toolswitch": "flash_toolswitch10_report.json",
    },
    "GLM": {
        "retry": "glm_retry10_report.json",
        "none": "glm_none10_report.json",
        "rollback": "glm_rollback10_report.json",
        "rewrite": "glm_rewrite10_report.json",
        "toolswitch": "glm_toolswitch10_report.json",
    },
}


def main():
    random.seed(0)
    for model, files in ARMS.items():
        resolved = {arm: set(json.loads((BASE / f).read_text(encoding="utf-8"))["resolved_ids"]) for arm, f in files.items()}
        stats = []
        for _ in range(5000):
            order = IDS[:]
            random.shuffle(order)
            cal, test = set(order[:24]), set(order[24:])
            best = max(resolved, key=lambda a: (len(resolved[a] & cal), a == "retry"))
            stats.append((
                len(resolved[best] & test),
                len(resolved["retry"] & test),
                max(len(resolved[a] & test) for a in resolved),
                len(set().union(*[resolved[a] & test for a in resolved])),
                best,
            ))
        n = len(stats)
        print(model, {
            "calibrated": round(sum(s[0] for s in stats) / n, 2),
            "retry": round(sum(s[1] for s in stats) / n, 2),
            "oracle": round(sum(s[2] for s in stats) / n, 2),
            "union": round(sum(s[3] for s in stats) / n, 2),
            "calibrated_wins": round(sum(s[0] > s[1] for s in stats) / n, 3),
            "ties": round(sum(s[0] == s[1] for s in stats) / n, 3),
        })


if __name__ == "__main__":
    main()
