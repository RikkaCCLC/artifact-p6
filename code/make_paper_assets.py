import json
import pathlib

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

ROOT = pathlib.Path(r".")
R = ROOT / "04_runs" / "d1_40"
FIG = ROOT / "paper" / "figures"
TAB = ROOT / "paper" / "tables"
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)

ARM_FILES = {
    "retry": R / "retry48_report.json",
    "none": R / "none48_report.json",
    "rollback": R / "rollback48_report.json",
    "rewrite": R / "rewrite48_report.json",
    "toolswitch": R / "flash_toolswitch10_report.json",
}


def load_status(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    s = {}
    for i in d.get("resolved_ids") or []:
        s[i] = 3  # resolved
    for i in d.get("empty_patch_ids") or []:
        s.setdefault(i, 1)  # empty
    for i in d.get("unresolved_ids") or []:
        s.setdefault(i, 2)  # unresolved
    for i in d.get("error_ids") or []:
        s.setdefault(i, 1)  # treat error like empty/invalid
    return s


status = {a: load_status(p) for a, p in ARM_FILES.items()}
arms = ["retry", "none", "rollback", "rewrite", "toolswitch"]
labels = ["Retry", "None", "Rollback", "Rewrite", "Tool"]

# ---- Fig 1: six real failure states, five arms ----
rows = [
    ("astropy-13236", "astropy__astropy-13236"),
    ("astropy-14508", "astropy__astropy-14508"),
    ("astropy-14995", "astropy__astropy-14995"),
    ("django-10880", "django__django-10880"),
    ("django-11333", "django__django-11333"),
    ("django-11451", "django__django-11451"),
]
M = np.zeros((len(rows), len(arms)), dtype=int)
for r, (_, full) in enumerate(rows):
    for c, a in enumerate(arms):
        M[r, c] = status[a].get(full, 0)

colors = ["#f2f2f2", "#bdbdbd", "#8c8c8c", "#2b8a3e"]
cmap = ListedColormap(colors)
fig, ax = plt.subplots(figsize=(3.7, 2.9))
ax.imshow(M, cmap=cmap, vmin=0, vmax=3, aspect="auto")
ax.set_xticks(range(len(arms)), labels, fontsize=6.5, rotation=0, ha="center")
ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7)
for r in range(len(rows)):
    for c in range(len(arms)):
        v = M[r, c]
        txt = {0: "?", 1: "E", 2: "U", 3: "R"}[v]
        color = "white" if v == 3 else "#333333"
        ax.text(c, r, txt, ha="center", va="center", fontsize=7, color=color, fontweight="bold")
ax.set_title("Same failure states, different arm outcomes", fontsize=8, pad=6)
ax.set_xlabel("Intervention arm", fontsize=7, labelpad=7)
ax.set_ylabel("Failure state (instance)", fontsize=7)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
legend = [Patch(facecolor=colors[3], label="R = resolved"),
          Patch(facecolor=colors[2], label="U = unresolved"),
          Patch(facecolor=colors[1], label="E = empty/error")]
ax.legend(handles=legend, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3,
          frameon=False, fontsize=6.0, handlelength=1.0, columnspacing=0.8)
fig.subplots_adjust(bottom=0.30)
fig.savefig(FIG / "fig1_arm_matrix.pdf", bbox_inches="tight", dpi=300)
fig.savefig(FIG / "fig1_arm_matrix.png", bbox_inches="tight", dpi=300)
plt.close(fig)

# ---- Fig 2: budget dose-response ----
steps = np.array([5, 10, 20, 40, 60])
resolved = np.array([2, 10, 24, 40, 44])
pct = resolved / 48 * 100
fig, ax = plt.subplots(figsize=(3.5, 2.5))
ax.plot(steps, pct, marker="o", color="#2b8a3e", linewidth=1.8, markersize=5)
for x, y, r in zip(steps, pct, resolved):
    ax.annotate(f"{r}/48", (x, y), textcoords="offset points", xytext=(0, 8),
                ha="center", fontsize=6.5, color="#333333")
ax.set_xticks(steps)
ax.set_xlabel("Retry budget (max continuation steps)", fontsize=7)
ax.set_ylabel("Resolved rate (%)", fontsize=7)
ax.set_ylim(0, 100)
ax.set_title("More budget, more recoveries (same 48 failures)", fontsize=8, pad=10)
ax.tick_params(labelsize=7)
ax.grid(axis="y", linestyle=":", linewidth=0.5, alpha=0.6)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.savefig(FIG / "fig2_budget.pdf", bbox_inches="tight", dpi=300)
fig.savefig(FIG / "fig2_budget.png", bbox_inches="tight", dpi=300)
plt.close(fig)

# ---- Fig 3: recovery by repository ----
ids = json.loads((ROOT / "_research" / "d1_48_ids.json").read_text(encoding="utf-8"))
flash_sets = [load_status(R / f) for f in [
    "retry48_report.json", "none48_report.json", "rollback48_report.json",
    "rewrite48_report.json", "flash_toolswitch10_report.json",
]]
glm_sets = [load_status(R / f) for f in [
    "glm_retry10_report.json", "glm_none10_report.json", "glm_rollback10_report.json",
    "glm_rewrite10_report.json", "glm_toolswitch10_report.json",
]]
repos = ["astropy", "django", "matplotlib", "scikit-learn"]
short = ["astropy", "django", "matplotlib", "scikit"]
flash_vals, glm_vals, totals = [], [], []
for repo in repos:
    members = [i for i in ids if i.split("__")[0] == repo]
    totals.append(len(members))
    flash_vals.append(sum(any(s.get(i) == 3 for s in flash_sets) for i in members))
    glm_vals.append(sum(any(s.get(i) == 3 for s in glm_sets) for i in members))

x = np.arange(len(repos))
width = 0.36
fig, ax = plt.subplots(figsize=(3.5, 2.3))
b1 = ax.bar(x - width / 2, flash_vals, width, label="Flash", color="#2b8a3e")
b2 = ax.bar(x + width / 2, glm_vals, width, label="GLM-4.6", color="#4c6ef5")
for bars, vals in [(b1, flash_vals), (b2, glm_vals)]:
    for b, v, n in zip(bars, vals, totals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.15, f"{v}/{n}",
                ha="center", va="bottom", fontsize=6)
ax.set_xticks(x, short, fontsize=7)
ax.set_ylabel("States recovered by any arm", fontsize=7)
ax.set_ylim(0, 12.5)
ax.tick_params(axis="y", labelsize=7)
ax.legend(frameon=False, fontsize=6.5, ncol=2, loc="upper right")
ax.grid(axis="y", linestyle=":", linewidth=0.5, alpha=0.5)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.savefig(FIG / "fig3_repo.pdf", bbox_inches="tight", dpi=300)
fig.savefig(FIG / "fig3_repo.png", bbox_inches="tight", dpi=300)
plt.close(fig)

# ---- Tables ----
def counts(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    return {
        "R": len(d.get("resolved_ids") or []),
        "U": len(d.get("unresolved_ids") or []),
        "E": len(d.get("empty_patch_ids") or []),
        "X": len(d.get("error_ids") or []),
    }


def table_tex(title, rows, caption, label):
    lines = [r"\begin{table*}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{5pt}",
             r"\begin{tabular}{lrrrrr}", r"\toprule",
             r"Arm & Resolved & Unresolved & Empty & Error & $\delta$ (\%) \\",
             r"\midrule"]
    for name, path in rows:
        c = counts(path)
        d = 100 * c["R"] / 48
        lines.append(f"{name} & {c['R']} & {c['U']} & {c['E']} & {c['X']} & {d:.1f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", f"\\caption{{{caption}}}", f"\\label{{{label}}}", r"\end{table*}"]
    return "\n".join(lines) + "\n"


flash_rows = [
    ("Retry", R / "retry48_report.json"),
    ("No-treatment", R / "none48_report.json"),
    ("Rollback", R / "rollback48_report.json"),
    ("Rewrite", R / "rewrite48_report.json"),
    ("Tool-switch", R / "flash_toolswitch10_report.json"),
]
glm_rows = [
    ("Retry", R / "glm_retry10_report.json"),
    ("No-treatment", R / "glm_none10_report.json"),
    ("Rollback", R / "glm_rollback10_report.json"),
    ("Rewrite", R / "glm_rewrite10_report.json"),
    ("Tool-switch", R / "glm_toolswitch10_report.json"),
]
(TAB / "table_flash.tex").write_text(table_tex(
    "Flash", flash_rows,
    r"Five intervention arms on 48 harness-confirmed failure states (DeepSeek-V4.1-Flash, 10-step budget). "
    r"$\delta$ is resolved/48; empty/error are arm failures, not missing data.",
    "tab:flash"), encoding="utf-8")
(TAB / "table_glm.tex").write_text(table_tex(
    "GLM", glm_rows,
    r"Five intervention arms on the same 48 failure states (GLM-4.6, 10-step budget). "
    r"$\delta$ is resolved/48; empty/error are arm failures, not missing data.",
    "tab:glm"), encoding="utf-8")

# Markdown versions
for name, rows in [("flash", flash_rows), ("glm", glm_rows)]:
    lines = ["| Arm | Resolved | Unresolved | Empty | Error | δ (%) |", "|---|---:|---:|---:|---:|---:|"]
    for arm, p in rows:
        c = counts(p)
        lines.append(f"| {arm} | {c['R']} | {c['U']} | {c['E']} | {c['X']} | {100*c['R']/48:.1f} |")
    (TAB / f"table_{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

print("figs", FIG / "fig1_arm_matrix.pdf", FIG / "fig2_budget.pdf")
print("tables", TAB)
