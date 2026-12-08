import pathlib

TAB = pathlib.Path(r".\paper\tables")
TAB.mkdir(parents=True, exist_ok=True)

# Table 4: triage signals
rows = [
    ("History length (messages)", "0.382", "[0.191, 0.583]"),
    ("Failed patch size (bytes)", "0.499", "[0.334, 0.662]"),
    ("Files touched", "0.458", "[0.308, 0.602]"),
    ("FAIL\\_TO\\_PASS count", "0.439", "[0.311, 0.583]"),
    ("Problem statement length", "0.406", "[0.228, 0.595]"),
    ("Test-run mentions", "0.329", "[0.177, 0.498]"),
    ("Edit mentions", "0.404", "[0.214, 0.596]"),
    ("Read mentions", "0.308", "[0.157, 0.465]"),
]
md = ["| Signal | AUC | 95% bootstrap CI |", "|---|---:|---|"]
for r in rows:
    md.append(f"| {r[0]} | {r[1]} | {r[2]} |")
(TAB / "table_triage.md").write_text("\n".join(md) + "\n", encoding="utf-8")

tex = [r"\begin{table}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{4pt}",
       r"\begin{tabular}{lrr}", r"\toprule",
       r"Signal & AUC & 95\% CI \\", r"\midrule"]
for name, a, ci in rows:
    tex.append(f"{name} & {a} & {ci} \\\\")
tex += [r"\midrule",
        r"\textit{Human (15 participants)} & & \\",
        r"Recovery probability & 0.589 & [0.571, 0.612] \\",
        r"Rescue decision & 0.529$^{*}$ & [0.516, 0.542] \\",
        r"First-arm correctness & 0.262$^{\dagger}$ & [0.233, 0.289] \\",
        r"\bottomrule", r"\end{tabular}",
        r"\caption{Triage signals. AUC is for predicting whether the failure state is resolved by at least one arm. $^{*}$Accuracy of the binary rescue decision. $^{\dagger}$Chosen arm resolves, or give-up when no arm resolves. Human CIs are clustered by participant.}",
        r"\label{tab:triage}", r"\end{table}"]
(TAB / "table_triage.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")

# Table 5: policy comparison
pol = [
    ("Flash", "Tool-switch (single)", 14, 48),
    ("Flash", "No-treatment (single)", 12, 48),
    ("Flash", "Retry 20 steps", 24, 96),
    ("Flash", "Retry 40 steps", 40, 192),
    ("Flash", "All five 10-step arms", 19, 240),
    ("GLM", "No-treatment (single)", 10, 48),
    ("GLM", "Tool-switch (single)", 6, 48),
    ("GLM", "Retry (single)", 5, 48),
    ("GLM", "All five 10-step arms", 13, 240),
]
md = ["| Model | Policy | Resolved | Cost units | Resolved/unit |", "|---|---|---:|---:|---:|"]
for m, p, r, c in pol:
    md.append(f"| {m} | {p} | {r} | {c} | {r/c:.3f} |")
(TAB / "table_policy.md").write_text("\n".join(md) + "\n", encoding="utf-8")
tex = [r"\begin{table*}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{5pt}",
       r"\begin{tabular}{llrrr}", r"\toprule",
       r"Model & Policy & Resolved & Cost units & Resolved/unit \\", r"\midrule"]
for m, p, r, c in pol:
    tex.append(f"{m} & {p} & {r} & {c} & {r/c:.3f} \\\\")
tex += [r"\bottomrule", r"\end{tabular}",
        r"\caption{Cost-aware allocation. One cost unit is one 10-step arm on all 48 states; 20/40-step retry costs 2/4 units. Raw resolved counts; empty patches remain failures.}",
        r"\label{tab:policy}", r"\end{table*}"]
(TAB / "table_policy.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")
print("\n".join(md))
