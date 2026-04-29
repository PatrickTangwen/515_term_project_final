# Training Scaffold

This directory contains the local scaffold for Part 2 and the model-side portion of Part 3.

## Files

- `prompting.py`: shared system prompt and prompt builders
- `normalize_output.py`: lightweight output-to-verdict normalization
- `train_dpo.py`: DPO training entrypoint skeleton
- `run_inference.py`: six-case inference entrypoint skeleton

## Intended usage

### DPO training

Example shape:

```bash
python training/train_dpo.py \
  --dataset data/dpo_small.json \
  --output-dir outputs/small
```

### Inference on the six final-project fact patterns

Example shape:

```bash
python training/run_inference.py \
  --model-path outputs/small \
  --output-path outputs/small/inference_results.json
```

### SMT comparison

Example shape:

```bash
python training/compare_with_smt.py \
  --model-results outputs/small/inference_results.json
```

## Fixed defaults

These entrypoints now keep the common settings fixed inside the code:

- training base model
- training seed
- training hyperparameters
- inference generation settings
- SMT verdict source path

The intended workflow is to change dataset/output locations, not internal knobs.
