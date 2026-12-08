# P6 Artifact (anonymous submission)

This package contains the failure-state benchmark, intervention runner, result
reports, paper figures/tables, and the anonymized human-evaluation materials for:

> *The Budget Is the State: Measuring Recoverability of Failed Coding Agents*

## Contents

```
instances/                48 failure-state manifests (history, failed.patch, test.patch,
                          problem.txt, replay_config.json, meta.json)
reports/                  per-arm harness reports (Flash / GLM / budget)
code/                     runner + analysis scripts
human_eval/               cases, participant prompt, response template,
                          anonymized response CSVs, public provenance, ANALYSIS.md
paper/                    main_full.pdf, figures, tables, section sources
README.md
```

## Not included

- API keys, SSH credentials, provider credentials.
- Raw SWE-bench images / datasets (use the public SWE-bench release).
- Internal working notes that are not needed to reproduce the paper.

## Reproduce

1. Pull the SWE-bench Verified instance images listed in `instances/*/meta.json`.
2. Install `sweagent` 1.0.1, `swe-rex` 1.4.0, `swebench` 5.0.2.
3. Put the model endpoint config at `/tmp/p6d0/model_api.json` (not included; use
   your own key/endpoint).
4. Run a state/arm:
   ```bash
   python code/sweagent_manifest_runner.py <instance_id> retry 10
   ```
5. Evaluate the resulting `pred.jsonl` with the SWE-bench harness.

## Human evaluation

- 15 anonymous participants, questionnaire on 2026-12-05.
- 30 balanced cases: 15 resolved by at least one arm, 15 by none.
- The response CSVs are pseudonymized (`Anonymous_01..15`); no names or contact
  details are included.
- Public provenance: `human_eval/human_responses/provenance.json`.

## Anonymous link

Upload this package to an anonymous artifact service (e.g., anonymous.4open.science
or an anonymized repository) and put the resulting URL in the paper's artifact
statement. Do not include author names, institution names, or personal repository
URLs in the upload.
