# 515 Final Term Project

This folder is organized as a final submission for the Law, Logic, and LLMs term project.

## Canonical Deliverables

| Deliverable | Location |
|---|---|
| DPO datasets | `data/dpo_small.json`, `data/dpo_medium.json`, `data/dpo_large.json` |
| Workflow notebook | `final_project_workflow.ipynb` |
| Final report | `final_report.md` |
| SMT specification | `smt/cot.smt` |
| Six SMT case files | `smt/cases/` |
| SMT verdicts | `results/smt_verdicts.json` |
| Model outputs | `results/{small,medium,large}/inference_results.json` |
| Summary tables | `results/{small,medium,large}/summary_table.md` |

## How to Run

Use the `pytorch_env` environment, then open and run:

```bash
conda activate pytorch_env
jupyter notebook final_project_workflow.ipynb
```

The notebook is the canonical execution path. It runs the workflow linearly:

1. check dependencies
2. validate datasets
3. rebuild SMT artifacts
4. train `small`, `medium`, and `large` DPO models
5. run inference on the six fact patterns
6. compare model outputs against SMT
7. collect report-facing results

## Project Layout

```text
data/       DPO datasets
smt/        SMT rule base, fact patterns, generated cases, and SMT verdicts
src/        Importable Python source used by the notebook
results/    Canonical generated outputs
archive/    Project 4 source material, older workflow notes, and legacy scripts
```

The final submission should be checked from `final_project_workflow.ipynb`, `final_report.md`, `data/`, `smt/`, `src/`, and `results/`.
