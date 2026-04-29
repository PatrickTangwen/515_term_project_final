# HPC Runbook

This runbook is the operational version of the project workflow for Part 2 and the model-side portion of Part 3.

The same workflow is also exposed in the notebook artifact:

- [final_project_workflow.ipynb](/Users/tangwenhua/Desktop/515_term_project/final_project_workflow.ipynb)

## 1. Environment

Always use:

```bash
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate pytorch_env
```

## 2. Pre-HPC local artifacts already prepared

- DPO datasets:
  - [data/dpo_small.json](/Users/tangwenhua/Desktop/515_term_project/data/dpo_small.json)
  - [data/dpo_medium.json](/Users/tangwenhua/Desktop/515_term_project/data/dpo_medium.json)
  - [data/dpo_large.json](/Users/tangwenhua/Desktop/515_term_project/data/dpo_large.json)
- SMT artifacts:
  - [project4/PartB/cot.smt](/Users/tangwenhua/Desktop/515_term_project/project4/PartB/cot.smt)
  - [smt/smt_verdicts.json](/Users/tangwenhua/Desktop/515_term_project/smt/smt_verdicts.json)
  - [smt/smt_verdict_summary.md](/Users/tangwenhua/Desktop/515_term_project/smt/smt_verdict_summary.md)
- Training / inference scaffold:
  - [training/train_dpo.py](/Users/tangwenhua/Desktop/515_term_project/training/train_dpo.py)
  - [training/run_inference.py](/Users/tangwenhua/Desktop/515_term_project/training/run_inference.py)
  - [training/compare_with_smt.py](/Users/tangwenhua/Desktop/515_term_project/training/compare_with_smt.py)
## 3. Check dependencies on HPC

```bash
python - <<'PY'
mods=['torch','transformers','datasets','trl','accelerate']
for name in mods:
    try:
        mod=__import__(name)
        print(name, 'OK', getattr(mod, '__version__', 'unknown'))
    except Exception as e:
        print(name, 'MISSING', e)
PY
```

If anything is missing on HPC, request installation before trying full training.

## 4. Optional smoke test

```bash
python training/train_dpo.py \
  --dataset data/dpo_small.json \
  --output-dir outputs/smoke_small \
  --dry-run

python training/run_inference.py \
  --model-path DUMMY \
  --output-path outputs/smoke_inference_preview.json \
  --dry-run
```

## 5. Real training commands

The base model, seed, and training settings are fixed inside `training/train_dpo.py`. Only the dataset and output directory should change.

### Small

```bash
python training/train_dpo.py \
  --dataset data/dpo_small.json \
  --output-dir outputs/small
```

### Medium

```bash
python training/train_dpo.py \
  --dataset data/dpo_medium.json \
  --output-dir outputs/medium
```

### Large

```bash
python training/train_dpo.py \
  --dataset data/dpo_large.json \
  --output-dir outputs/large
```

## 6. Inference on the six provided fact patterns

Generation settings are fixed inside `training/run_inference.py`.

### Small model

```bash
python training/run_inference.py \
  --model-path outputs/small \
  --output-path outputs/small/inference_results.json
```

### Medium model

```bash
python training/run_inference.py \
  --model-path outputs/medium \
  --output-path outputs/medium/inference_results.json
```

### Large model

```bash
python training/run_inference.py \
  --model-path outputs/large \
  --output-path outputs/large/inference_results.json
```

## 7. Build comparison tables against SMT

### Small

```bash
python training/compare_with_smt.py \
  --model-results outputs/small/inference_results.json
```

### Medium

```bash
python training/compare_with_smt.py \
  --model-results outputs/medium/inference_results.json
```

### Large

```bash
python training/compare_with_smt.py \
  --model-results outputs/large/inference_results.json
```

## 8. Files to bring back or preserve

At minimum keep:

- `outputs/small/`
- `outputs/medium/`
- `outputs/large/`
- training logs
- model checkpoints actually used for inference

The important final artifacts are:

- `outputs/*/inference_results.json`
- `outputs/*/comparison.json`
- `outputs/*/summary_table.md`

If you want to collect the report-facing artifacts into one folder, run:

```bash
python scripts/collect_final_results.py
```

By default this creates:

- `final_results_bundle/`

## 9. Current SMT baseline for Part 3

Current SMT-side verdicts:

- `Alex` -> `Yes`
- `Maria` -> `Ambiguous`
- `James` -> `Yes`
- `Linda` -> `Yes`
- `Carlos` -> `Ambiguous`
- `Sophie` -> `Yes`

See:

- [smt/smt_verdicts.json](/Users/tangwenhua/Desktop/515_term_project/smt/smt_verdicts.json)
- [smt/smt_verdict_summary.md](/Users/tangwenhua/Desktop/515_term_project/smt/smt_verdict_summary.md)

## 10. Notebook-first use

If you want one artifact to drive the whole workflow, use:

- [final_project_workflow.ipynb](/Users/tangwenhua/Desktop/515_term_project/final_project_workflow.ipynb)

That notebook is intended to orchestrate the same steps above from one place.
