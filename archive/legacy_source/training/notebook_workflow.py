from __future__ import annotations

import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = {
    "small": {
        "dataset": ROOT / "data" / "dpo_small.json",
        "output_dir": ROOT / "outputs" / "small",
    },
    "medium": {
        "dataset": ROOT / "data" / "dpo_medium.json",
        "output_dir": ROOT / "outputs" / "medium",
    },
    "large": {
        "dataset": ROOT / "data" / "dpo_large.json",
        "output_dir": ROOT / "outputs" / "large",
    },
}


def run_cmd(args):
    print("$", " ".join(str(x) for x in args))
    result = subprocess.run(args, cwd=ROOT, text=True, capture_output=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed with exit code {result.returncode}")
    return result


def run_validation():
    run_cmd(["python", "scripts/validate_dpo_datasets.py"])


def run_smt_pipeline():
    run_cmd(["python", "scripts/build_smt_case_specs.py"])
    run_cmd(["python", "scripts/render_smt_case_skeletons.py"])
    run_cmd(["python", "scripts/run_smt_evaluation.py"])


def run_training(label):
    cfg = EXPERIMENTS[label]
    run_cmd(
        [
            "python",
            "training/train_dpo.py",
            "--dataset",
            str(cfg["dataset"]),
            "--output-dir",
            str(cfg["output_dir"]),
        ]
    )


def run_inference(label):
    cfg = EXPERIMENTS[label]
    run_cmd(
        [
            "python",
            "training/run_inference.py",
            "--model-path",
            str(cfg["output_dir"]),
            "--output-path",
            str(cfg["output_dir"] / "inference_results.json"),
        ]
    )


def run_comparison(label):
    cfg = EXPERIMENTS[label]
    run_cmd(
        [
            "python",
            "training/compare_with_smt.py",
            "--model-results",
            str(cfg["output_dir"] / "inference_results.json"),
        ]
    )


def collect_results(dest="515_results"):
    run_cmd(["python", "scripts/collect_final_results.py", "--dest", dest])


def read_text(path):
    return Path(path).read_text()


def summary_table_path(label):
    return EXPERIMENTS[label]["output_dir"] / "summary_table.md"


def results_dir(label):
    return EXPERIMENTS[label]["output_dir"]
