import json
import math
import pathlib
import re

import numpy as np
import pandas as pd

ROOT = pathlib.Path(r".")
R = ROOT / "04_runs"
META = json.loads((ROOT / "_research" / "p6_verified_meta.json").read_text(encoding="utf-8"))
IDS = json.loads((ROOT / "_research" / "d1_48_ids.json").read_text(encoding="utf-8"))
REPORTS = {
    "retry": R / "d1_40" / "retry48_report.json",
    "none": R / "d1_40" / "none48_report.json",
    "rollback": R / "d1_40" / "rollback48_report.json",
    "rewrite": R / "d1_40" / "rewrite48_report.json",
}
TEST_RE = re.compile(r"(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$|_test\.py$", re.I)
SCAN = [json.loads(line) for line in (ROOT / "_research" / "p3_invalid_scan2.jsonl").open(encoding="utf-8")]
scan_by = {}
for x in SCAN:
    if "deepseek--deepseek-chat" in x["model_dir"]:
        scan_by.setdefault(x["instance"], x)

outcomes = {}
for arm, path in REPORTS.items():
    d = json.loads(path.read_text(encoding="utf-8"))
    s = {}
    for i in d.get("resolved_ids") or []:
        s[i] = 1
    for key in ("unresolved_ids", "empty_patch_ids", "error_ids"):
        for i in d.get(key) or []:
            s.setdefault(i, 0)
    outcomes[arm] = s


def find_dir(inst):
    for base in (R / "d1_40", R / "d1_40b", R / "d1_instances"):
        p = base / inst
        if (p / "history.json").exists():
            return p
    raise FileNotFoundError(inst)


rows = []
for inst in IDS:
    d = find_dir(inst)
    hist = json.loads((d / "history.json").read_text(encoding="utf-8"))
    patch = (d / "failed.patch").read_text(encoding="utf-8")
    meta = META.get(inst, {})
    f2p = meta.get("FAIL_TO_PASS") or []
    if isinstance(f2p, str):
        f2p = json.loads(f2p)
    paths = [ln[6:].strip() for ln in patch.splitlines() if ln.startswith("+++ b/")]
    rows.append({
        "instance": inst,
        "repo": inst.split("__")[0],
        "hist_msgs": len(hist),
        "failed_patch_bytes": len(patch),
        "patch_files": sum(1 for ln in patch.splitlines() if ln.startswith("diff --git ")),
        "test_files": sum(1 for p in paths if TEST_RE.search(p)),
        "f2p_count": len(f2p),
        "problem_len": len((d / "problem.txt").read_text(encoding="utf-8")),
        "p3_steps": (scan_by.get(inst) or {}).get("n_steps", 0),
        "retry": outcomes["retry"].get(inst, 0),
        "none": outcomes["none"].get(inst, 0),
        "rollback": outcomes["rollback"].get(inst, 0),
        "rewrite": outcomes["rewrite"].get(inst, 0),
    })
df = pd.DataFrame(rows)
df["any_resolved"] = df[["retry", "none", "rollback", "rewrite"]].max(axis=1)
df.to_csv(ROOT / "_research" / "triage48.csv", index=False, encoding="utf-8")

print("n", len(df))
print("positives any", int(df.any_resolved.sum()), "retry", int(df.retry.sum()), "none", int(df.none.sum()),
      "rollback", int(df.rollback.sum()), "rewrite", int(df.rewrite.sum()))
print(df.groupby("repo").agg(n=("instance", "size"), any=("any_resolved", "mean")).to_string())
print("\nfeature means by any_resolved")
print(df.groupby("any_resolved")[["hist_msgs", "failed_patch_bytes", "patch_files", "test_files", "f2p_count", "problem_len", "p3_steps"]].mean().to_string())


def auc(y, x):
    y = np.asarray(y)
    x = np.asarray(x, dtype=float)
    pos, neg = x[y == 1], x[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    return float((np.sum(pos[:, None] > neg[None, :]) + 0.5 * np.sum(pos[:, None] == neg[None, :])) / (len(pos) * len(neg)))


def boot_auc(y, x, reps=1000, seed=1):
    rng = np.random.default_rng(seed)
    vals = []
    n = len(y)
    for _ in range(reps):
        idx = rng.integers(0, n, n)
        if len(set(np.asarray(y)[idx])) < 2:
            continue
        vals.append(auc(np.asarray(y)[idx], np.asarray(x)[idx]))
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


y = df["any_resolved"].to_numpy()
feats = ["hist_msgs", "failed_patch_bytes", "patch_files", "test_files", "f2p_count", "problem_len", "p3_steps"]
lines = ["# Triage 48 · 特征与“至少一臂能救”", "",
         f"- n={len(df)}，any_resolved={int(y.sum())}（{y.mean():.1%}）",
         f"- retry={int(df.retry.sum())}，none={int(df.none.sum())}，rollback={int(df.rollback.sum())}，rewrite={int(df.rewrite.sum())}",
         "", "## 单变量 AUC（连续特征，越大越接近 1）", "",
         "| feature | AUC | 95% bootstrap CI |", "|---|---:|---|"]
for f in feats:
    a = auc(y, df[f].to_numpy())
    lo, hi = boot_auc(y, df[f].to_numpy())
    lines.append(f"| {f} | {a:.3f} | [{lo:.3f}, {hi:.3f}] |")

# simple threshold rule: for each feature and direction, pick threshold maximizing F1 (in-sample) then LOO evaluate
lines += ["", "## 单阈值规则（in-sample 选择，LOO 评估）", "",
          "| feature | rule | in-sample F1 | LOO F1 | LOO precision | LOO recall |", "|---|---|---:|---:|---:|---:|"]
best = None
for f in feats:
    x = df[f].to_numpy(dtype=float)
    vals = np.unique(x)
    cands = [(v, ">=") for v in vals] + [(v, "<=") for v in vals]
    for thr, op in cands:
        pred = (x >= thr) if op == ">=" else (x <= thr)
        tp = int(((pred == 1) & (y == 1)).sum())
        fp = int(((pred == 1) & (y == 0)).sum())
        fn = int(((pred == 0) & (y == 1)).sum())
        f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0
        if best is None or f1 > best[0]:
            best = (f1, f, thr, op)
    # LOO for this feature's best rule
    if best and best[1] == f:
        pass

# redo with LOO per feature, choose in-sample best then LOO
for f in feats:
    x = df[f].to_numpy(dtype=float)
    best_local = None
    for thr in np.unique(x):
        for op in (">=", "<="):
            pred = (x >= thr) if op == ">=" else (x <= thr)
            tp = int(((pred == 1) & (y == 1)).sum())
            fp = int(((pred == 1) & (y == 0)).sum())
            fn = int(((pred == 0) & (y == 1)).sum())
            f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0
            if best_local is None or f1 > best_local[0]:
                best_local = (f1, thr, op)
    f1, thr, op = best_local
    preds = []
    for i in range(len(df)):
        train = np.ones(len(df), dtype=bool)
        train[i] = False
        xb = x[train]
        yb = y[train]
        best_loo = None
        for t in np.unique(xb):
            for o in (">=", "<="):
                p = (xb >= t) if o == ">=" else (xb <= t)
                tp = int(((p == 1) & (yb == 1)).sum())
                fp = int(((p == 1) & (yb == 0)).sum())
                fn = int(((p == 0) & (yb == 1)).sum())
                f1b = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0
                if best_loo is None or f1b > best_loo[0]:
                    best_loo = (f1b, t, o)
        _, t, o = best_loo
        preds.append(int((x[i] >= t) if o == ">=" else (x[i] <= t)))
    preds = np.array(preds)
    tp = int(((preds == 1) & (y == 1)).sum())
    fp = int(((preds == 1) & (y == 0)).sum())
    fn = int(((preds == 0) & (y == 1)).sum())
    loo_f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0
    prec = tp / (tp + fp) if (tp + fp) else 0
    rec = tp / (tp + fn) if (tp + fn) else 0
    lines.append(f"| {f} | {op} {thr:g} | {f1:.3f} | {loo_f1:.3f} | {prec:.3f} | {rec:.3f} |")

lines += ["", "## 观察", "",
          "- 48 条里至少一臂能救的比例见上；单变量特征很弱，符合“多数失败是能力上限”的预期。",
          "- 任何单阈值规则都有明显过拟合；最终 triage 需要 40–60 条上做正则化模型 + 交叉验证，而不是这里的小样本规则。",
          "- 这份表用于筛特征，不作为最终 AUC 结论。"]
(ROOT / "_research" / "triage48.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
