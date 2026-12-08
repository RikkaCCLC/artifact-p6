import json
import pathlib

ROOT = pathlib.Path(r".")
R = ROOT / "04_runs" / "d1_40"
IDS = json.loads((ROOT / "_research" / "d1_48_ids.json").read_text(encoding="utf-8"))


def load(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    return set(d.get("resolved_ids") or []), set(d.get("empty_patch_ids") or [])


flash = {
    "retry10": load(R / "retry48_report.json"),
    "retry20": load(R / "retry20step_report.json"),
    "retry40": load(R / "retry40step_report.json"),
    "none10": load(R / "none48_report.json"),
    "toolswitch10": load(R / "flash_toolswitch10_report.json"),
    "rollback10": load(R / "rollback48_report.json"),
    "rewrite10": load(R / "rewrite48_report.json"),
}
glm = {
    "retry10": load(R / "glm_retry10_report.json"),
    "none10": load(R / "glm_none10_report.json"),
    "toolswitch10": load(R / "glm_toolswitch10_report.json"),
    "rollback10": load(R / "glm_rollback10_report.json"),
    "rewrite10": load(R / "glm_rewrite10_report.json"),
}
# convert (resolved, empty) to resolved set
flash = {k: v[0] for k, v in flash.items()}
glm = {k: v[0] for k, v in glm.items()}

allids = set(IDS)


def seq(arms, cost_units, budget_units=None):
    unresolved = set(allids)
    cost = 0.0
    for arm in arms:
        unit = cost_units.get(arm, 1)
        cost += len(unresolved) * unit
        unresolved -= arms[arm] if False else set()
    return None


def sequential(sets, arms, costs):
    unresolved = set(allids)
    cost = 0.0
    for arm in arms:
        cost += len(unresolved) * costs.get(arm, 1)
        unresolved -= sets[arm]
    return len(allids) - len(unresolved), cost


def fixed(sets, arms, costs):
    resolved = set().union(*[sets[a] for a in arms])
    cost = sum(len(allids) * costs.get(a, 1) for a in arms)
    return len(resolved), cost


def report(name, arms_set, costs, note=""):
    lines = [f"## {name}", "", "| policy | resolved | cost units | resolved/unit |", "|---|---:|---:|---:|"]
    # fixed single arms
    for arm in arms_set:
        r = len(arms_set[arm]); c = len(allids) * costs.get(arm, 1)
        lines.append(f"| fixed {arm} | {r} | {c:.0f} | {r/c:.3f} |")
    # fixed same-budget (10-step) arms only
    base_arms = [a for a in arms_set if a.endswith("10")]
    r, c = fixed(arms_set, base_arms, costs)
    lines.append(f"| fixed all 10-step arms | {r} | {c:.0f} | {r/c:.3f} |")
    # sequential orders
    for order in [
        ["none10", "toolswitch10", "retry10"],
        ["toolswitch10", "none10", "retry10"],
        ["retry10", "none10", "toolswitch10"],
        ["none10", "toolswitch10", "rewrite10", "retry10", "rollback10"],
    ]:
        if not all(a in arms_set for a in order):
            continue
        r, c = sequential(arms_set, order, costs)
        lines.append(f"| seq {'→'.join(order)} | {r} | {c:.0f} | {r/c:.3f} |")
    if note:
        lines += ["", note]
    lines.append("")
    return "\n".join(lines)


costs_flash = {"retry10": 1, "retry20": 2, "retry40": 4, "none10": 1, "toolswitch10": 1, "rollback10": 1, "rewrite10": 1}
costs_glm = {"retry10": 1, "none10": 1, "toolswitch10": 1, "rollback10": 1, "rewrite10": 1}
lines = ["# 预算/臂策略对比（成本单位：1 = 一个 10 步臂跑 48 条）", "",
         "> 用现有 resolved 集合模拟；cost 按 token 近似：10 步=1，20 步=2，40 步=4。", "",
         report("Flash", flash, costs_flash), report("GLM", glm, costs_glm)]
(ROOT / "_research" / "POLICY.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
