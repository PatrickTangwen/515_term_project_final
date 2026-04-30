# 515 Final Term Project

This folder is organized as a final submission for the Law, Logic, and LLMs term project.

## Canonical Deliverables


| Deliverable        | Location                                                             |
| ------------------ | -------------------------------------------------------------------- |
| DPO datasets       | `data/dpo_small.json`, `data/dpo_medium.json`, `data/dpo_large.json` |
| Workflow notebook  | `final_project_workflow.ipynb`                                       |
| Final report       | `final_report.md`                                                    |
| SMT specification  | `smt/cot.smt`                                                        |
| Six SMT case files | `smt/cases/`                                                         |
| SMT verdicts       | `results_for_submission/smt_verdicts.json`                           |
| Model outputs      | `results_for_submission/{Small,Medium,Large}/inference_results.json` |
| Comparisons        | `results_for_submission/{Small,Medium,Large}/comparison.json`        |
| Summary tables     | `results_for_submission/{Small,Medium,Large}/summary_table.md`       |


## How to Run

run the following notebook:

```bash
final_project_workflow.ipynb
```

The notebook runs the workflow in order:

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
results_for_submission/    HPC-generated final outputs
```

The final submission can be checked from `final_project_workflow.ipynb`, `final_report.md`, `data/`, `smt/`, `src/`, and `results_for_submission/`.
