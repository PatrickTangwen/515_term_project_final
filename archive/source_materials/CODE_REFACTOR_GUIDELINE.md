# Code Refactor Guideline

## Goal

Refactor this folder into a **simple, submission-oriented project layout** for the final term project. The final structure should be easy for another person to read, easy to rerun from a single notebook, and easy to check against the course deliverables.

This guideline is meant to be strict enough that another LLM can use it as the implementation contract.

---

## Primary Design Objective

The refactored project should optimize for these two use cases:

1. **One-notebook execution**: I can open one notebook and run the full workflow from top to bottom.
2. **Submission clarity**: I can immediately point to the required deliverables:
   - dataset (all three sizes)
   - training code or notebook
   - SMT specification
   - six fact patterns with model outputs and SMT verdicts
   - a summary table for each model size
   - final report

The project should **not** optimize for flexible orchestration, multiple execution styles, or extra internal abstractions unless they clearly simplify the structure.

---

## Non-Negotiable Refactor Constraints

### 1. Keep the deliverables explicit

The final file structure must make it obvious where these items are:

- dataset: all three JSON files
- training notebook
- SMT specification
- model outputs for the six fact patterns
- SMT verdicts
- summary tables for `small`, `medium`, `large`
- final report

There should be no ambiguity about where a grader should look.

### 2. Prefer one canonical location per artifact

Do not keep duplicate versions of the same conceptual artifact in multiple folders unless one is clearly marked as archived source material.

Examples of bad duplication in the current folder:

- `outputs/` vs `515_results/`
- multiple notebook variants for the same workflow
- multiple summary documents covering the same results
- helper layers that restate the same run logic in several places

After refactor, each important artifact should have **one canonical home**.

### 3. Separate source files from generated artifacts

The project should clearly distinguish:

- source code / source notebook
- static input data
- SMT source and SMT-generated case files
- model outputs / generated results
- report files
- archived old material

Generated outputs should not be mixed into the same directory as reusable source logic unless there is a strong reason.

### 4. Notebook-first, not shell-wrapper-first

The workflow notebook should expose the actual execution logic in notebook cells.

Do **not** hide the real workflow behind an abstract orchestration layer such as:

- a wrapper module that just dispatches subprocess calls
- a notebook that mostly calls helper functions like `run_training(label)`
- a notebook that mostly shells out to scripts without showing the core logic

Small helper functions are acceptable, but the notebook must visibly contain the real workflow steps.

### 5. No boolean “skip” orchestration pattern

Do **not** use this pattern:

```python
if RUN_VALIDATION:
    run_cmd(['python', 'scripts/validate_dpo_datasets.py'])
else:
    print('RUN_VALIDATION is False; skipping dataset validation.')

if RUN_SMT_PIPELINE:
    run_cmd(['python', 'scripts/build_smt_case_specs.py'])
    run_cmd(['python', 'scripts/render_smt_case_skeletons.py'])
    run_cmd(['python', 'scripts/run_smt_evaluation.py'])
else:
    print('RUN_SMT_PIPELINE is False; skipping SMT rebuild.')
```

This pattern is explicitly **undesired**.

Reason:

- it makes the notebook feel like a control panel rather than a readable workflow
- it assumes I want runtime branching instead of a straightforward linear run
- it hides the expected execution order behind boolean gates

Preferred alternative:

- one linear notebook
- one section per step
- each code cell directly performs the intended action
- if I want to rerun only one part, I will rerun that cell manually

### 6. Avoid environment-specific clutter in the core structure

The project may mention that it is intended to run in `pytorch_env`, but the structure should not be organized around HPC-specific wrappers, `slurm`, or extra deployment layers.

The notebook should be runnable anywhere the dependencies exist, with HPC being one execution environment rather than the whole design center.

### 7. Minimal interface surface

Do not expose a large number of runtime flags, optional pathways, or “advanced” interfaces unless they are necessary for the required workflow.

The refactor should reduce interface complexity, not add more.

### 8. Minimal type annotation style

Keep function argument type annotations minimal. Do not introduce complex signatures.

### 9. No hacky fallback logic

Do not add degradation handling, fallback branches, heuristics, or post-processing bandages that are not faithful to the project’s actual algorithmic intent.

---

## Required Final Deliverables to Preserve

The refactored project must still preserve or clearly produce all of the following:

1. **Dataset**
   - `small`
   - `medium`
   - `large`

2. **Training code or notebook**
   - one canonical notebook should satisfy this requirement

3. **SMT specification**
   - based on Project 4 `cot.smt`

4. **Six fact patterns with model outputs and SMT verdicts**
   - for all three model sizes

5. **A summary table for each model size**
   - `small`
   - `medium`
   - `large`

6. **Final report**

---

## Canonical Target Structure

Use a structure close to this:

```text
515_term_project/
├── README.md
├── final_project_workflow.ipynb
├── final_report.md
├── data/
│   ├── dpo_small.json
│   ├── dpo_medium.json
│   └── dpo_large.json
├── smt/
│   ├── cot.smt
│   ├── fact_patterns.json
│   ├── fact_pattern_mappings.json
│   ├── case_specs.json
│   ├── cases/
│   │   ├── case_1.smt2
│   │   ├── case_2.smt2
│   │   ├── case_3.smt2
│   │   ├── case_4.smt2
│   │   ├── case_5.smt2
│   │   └── case_6.smt2
│   ├── smt_verdicts.json
│   └── smt_verdict_summary.md
├── src/
│   ├── data_pipeline.py
│   ├── smt_pipeline.py
│   ├── train_dpo.py
│   ├── run_inference.py
│   ├── compare_results.py
│   └── collect_results.py
├── results/
│   ├── small/
│   │   ├── training_manifest.json
│   │   ├── inference_results.json
│   │   ├── comparison.json
│   │   └── summary_table.md
│   ├── medium/
│   │   ├── training_manifest.json
│   │   ├── inference_results.json
│   │   ├── comparison.json
│   │   └── summary_table.md
│   ├── large/
│   │   ├── training_manifest.json
│   │   ├── inference_results.json
│   │   ├── comparison.json
│   │   └── summary_table.md
│   ├── smt_verdicts.json
│   ├── smt_verdict_summary.md
│   └── final_results_summary.md
└── archive/
    └── project4/
```

This exact naming is not mandatory, but the structure should satisfy the same logic:

- one top-level notebook
- one top-level final report
- one dataset directory
- one SMT directory
- one source-code directory
- one results directory
- one archive directory

---

## Directory-by-Directory Refactor Rules

### `data/`

Keep only the three canonical DPO datasets:

- `dpo_small.json`
- `dpo_medium.json`
- `dpo_large.json`

No extra drafts, alternate variants, or overlap-check artifacts should live here unless they are direct source inputs.

### `smt/`

This directory should contain:

- the canonical SMT rule base (`cot.smt`)
- the six fact patterns
- the mapping file
- the generated case specs
- the rendered per-case SMT files
- the final SMT verdict outputs

Important:

- `cot.smt` should be copied or moved here as the canonical SMT specification used by the final project
- the project should not require a grader to navigate into `project4/PartB/` just to find the final SMT spec

### `src/`

All reusable Python source logic should live here.

Refactor current logic so that CLI scripts become importable modules with clean functions. The notebook should call those functions directly where practical.

Expected logical responsibilities:

- `data_pipeline.py`
  - dataset validation
  - dataset overlap checks

- `smt_pipeline.py`
  - build SMT case specs
  - render case files
  - run SMT evaluation

- `train_dpo.py`
  - DPO training logic

- `run_inference.py`
  - six-case inference logic

- `compare_results.py`
  - compare model outputs against SMT

- `collect_results.py`
  - collect final report-facing artifacts into the results folder

If the final source layout uses different filenames, the separation of responsibilities should still look this clean.

### `results/`

This should be the **single canonical output directory**.

Do not keep both:

- `outputs/`
- `515_results/`

Choose one. The preferred choice is `results/`.

Each model size should have one subdirectory with:

- `training_manifest.json`
- `inference_results.json`
- `comparison.json`
- `summary_table.md`

The SMT baseline summary used during evaluation should also be available here.

### `archive/`

Move legacy or source-history materials here, especially:

- current `project4/`
- old drafts
- obsolete notebooks
- intermediate planning files that are not needed for submission

If old material is only preserved for provenance, it should not clutter the top-level project.

---

## Notebook Refactor Rules

The notebook is the most important part of this refactor.

### Required notebook behavior

The notebook should run the full project in this order:

1. import utilities and set paths
2. check required dependencies
3. validate datasets
4. rebuild SMT artifacts
5. run SMT evaluation
6. train `small`
7. run `small` inference
8. run `small` comparison
9. train `medium`
10. run `medium` inference
11. run `medium` comparison
12. train `large`
13. run `large` inference
14. run `large` comparison
15. collect final results
16. display or summarize final report-facing outputs

### Notebook style rules

- Prefer **direct, linear cells**
- Do not use configuration booleans like `RUN_X = True/False`
- Do not print “skipping” messages
- Do not build a dashboard-style control cell
- Do not make the notebook depend on subprocess dispatch for the whole workflow
- Do not hide the core logic in a helper such as `notebook_workflow.py`

### Acceptable notebook abstraction

Small helper functions are acceptable, for example:

- path helpers
- concise JSON readers
- a short utility for rendering summary text

But the main workflow steps themselves should remain visible in the notebook.

### Preferred implementation approach

Refactor the current command-line scripts so the notebook can call Python functions directly, e.g.:

```python
from src.train_dpo import train_model
from src.run_inference import run_inference_on_fact_patterns
from src.compare_results import compare_against_smt
```

This is preferred over:

```python
subprocess.run(["python", "training/train_dpo.py", ...])
```

The notebook should show the real project logic, not act as a shell launcher.

---

## Files to Remove, Merge, or Demote

### Remove from top-level final structure

These should not remain as first-class top-level workflow files after refactor:

- `HPC_RUNBOOK.md`
- `plan.md`
- `report_results_section_draft.md`
- `final_project_hpc_workflow.ipynb`
- `output/jupyter-notebook/...`
- `hpc/`
- `training/notebook_workflow.py`

Reason:

- they are workflow scaffolding, drafts, or duplicate entrypoints
- they make the folder harder to understand

### Demote to archive or remove if redundant

- `project4/` should become archival unless some exact files still need to be referenced
- `.DS_Store`
- `__pycache__`
- smoke-test outputs
- duplicate summary documents if the same information is already represented in the final results folder

### Merge and simplify

- merge `training/` and `scripts/` into one clean source directory such as `src/`
- unify `outputs/` and `515_results/` into one canonical `results/`
- keep only one notebook entrypoint

---

## Canonical Artifact Mapping

After refactor, a grader should be able to locate each required deliverable immediately:

| Deliverable | Canonical location |
|---|---|
| Dataset (all three sizes) | `data/` |
| Training code or notebook | `final_project_workflow.ipynb` and `src/` |
| SMT specification | `smt/cot.smt` |
| Six fact patterns with model outputs and SMT verdicts | `results/{small,medium,large}/inference_results.json` plus `results/smt_verdicts.json` |
| Summary table for each model size | `results/{small,medium,large}/summary_table.md` |
| Final report | `final_report.md` |

This mapping must remain obvious in the refactored structure.

---

## Refactor Implementation Guidance

### Step 1: Freeze the final public interface

The final interface should be:

- one notebook: `final_project_workflow.ipynb`
- one report: `final_report.md`
- one results directory: `results/`

### Step 2: Consolidate reusable code

Move scattered logic from:

- `training/`
- `scripts/`

into a single clean source directory.

### Step 3: Make logic importable

Refactor command-line scripts so the notebook can call Python functions directly.

### Step 4: Consolidate outputs

Unify all generated final artifacts into one output directory.

### Step 5: Demote legacy material

Move Project 4 and older scaffolding into `archive/`.

### Step 6: Clean the top level

The top level should be visually small and legible.

Bad top-level state:

- many notebooks
- many markdown drafts
- mixed source and outputs
- multiple workflow styles

Good top-level state:

- one notebook
- one report
- a few clearly named directories

---

## Acceptance Checklist

The refactor is complete only if all of the following are true:

1. There is exactly one canonical workflow notebook.
2. The notebook can be run top-to-bottom without relying on boolean skip flags.
3. The notebook exposes the real workflow steps directly in cells.
4. There is exactly one canonical results directory.
5. The SMT specification used by the final project is clearly available as `smt/cot.smt` or an equally direct equivalent.
6. A grader can locate every required deliverable without reading multiple planning files.
7. There are no duplicate top-level workflow entrypoints.
8. There is no `notebook_workflow.py`-style hidden orchestration layer controlling the notebook.
9. `outputs/` and `515_results/` are not both retained as competing final output homes.
10. The top level looks like a final submission folder, not an active scratch workspace.

---

## Final Instruction to the Refactoring LLM

When refactoring this folder:

- optimize for clarity, not flexibility
- optimize for one-notebook execution, not multi-mode orchestration
- prefer directness over wrappers
- remove duplicate artifact homes
- keep only one obvious place for each deliverable
- preserve all required course outputs
- make the final folder feel like a clean final submission, not an internal development workspace
