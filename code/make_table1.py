import json
import pathlib
import statistics

ROOT = pathlib.Path(r".")
R = ROOT / "04_runs"
IDS = json.loads((ROOT / "_research" / "d1_48_ids.json").read_text(encoding="utf-8"))
cand = []
for f in ["d1_40_instances.json", "d1_40b_instances.json"]:
    cand += json.loads((ROOT / "_research" / f).read_text(encoding="utf-8"))
cand_ids = {x["instance"] for x in cand}
assert len(cand_ids) == 80, len(cand_ids)
included = set(IDS)
excluded = cand_ids - included


def repo(i):
    return i.split("__")[0]


def find_dir(i):
    for base in (R / "d1_40", R / "d1_40b", R / "d1_instances"):
        p = base / i
        if (p / "failed.patch").exists():
            return p
    raise FileNotFoundError(i)


rows = []
for r in ["astropy", "django", "matplotlib", "scikit-learn"]:
    ins = [i for i in IDS if repo(i) == r]
    sizes = [(find_dir(i) / "failed.patch").stat().st_size for i in ins]
    rows.append({
        "repo": r,
        "included": len(ins),
        "candidates": len([i for i in cand_ids if repo(i) == r]),
        "excluded": len([i for i in excluded if repo(i) == r]),
        "median_bytes": int(statistics.median(sizes)) if sizes else 0,
        "min_bytes": min(sizes) if sizes else 0,
        "max_bytes": max(sizes) if sizes else 0,
    })
total = {
    "repo": "Total",
    "included": len(IDS),
    "candidates": len(cand_ids),
    "excluded": len(excluded),
    "median_bytes": int(statistics.median([(find_dir(i) / "failed.patch").stat().st_size for i in IDS])),
    "min_bytes": min((find_dir(i) / "failed.patch").stat().st_size for i in IDS),
    "max_bytes": max((find_dir(i) / "failed.patch").stat().st_size for i in IDS),
}
rows.append(total)

md = ["| Repository | Included failure states | Candidate patches | Excluded (harness resolved) | Median failed patch (B) | Range (B) |",
      "|---|---:|---:|---:|---:|---:|"]
for x in rows:
    md.append(f"| {x['repo']} | {x['included']} | {x['candidates']} | {x['excluded']} | {x['median_bytes']} | {x['min_bytes']}–{x['max_bytes']} |")
(TAB := ROOT / "paper" / "tables").mkdir(parents=True, exist_ok=True)
(TAB / "table_benchmark.md").write_text("\n".join(md) + "\n", encoding="utf-8")

tex = [r"\begin{table}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{4pt}",
       r"\begin{tabular}{lrrrr}", r"\toprule",
       r"Repository & Included & Candidates & Excluded & Median patch (B) \\", r"\midrule"]
for x in rows:
    tex.append(f"{x['repo']} & {x['included']} & {x['candidates']} & {x['excluded']} & {x['median_bytes']} \\\\")
tex += [r"\bottomrule", r"\end{tabular}",
        r"\caption{Failure-state benchmark composition. Candidates are harness-checked P3 failed patches; excluded candidates were actually resolved by the harness and are not failures. Patch size is the failed patch at the failure point.}",
        r"\label{tab:benchmark}", r"\end{table}"]
(TAB / "table_benchmark.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")
print("\n".join(md))
