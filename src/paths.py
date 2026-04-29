from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SMT_DIR = ROOT / "smt"
RESULTS_DIR = ROOT / "results"

DATASETS = {
    "small": DATA_DIR / "dpo_small.json",
    "medium": DATA_DIR / "dpo_medium.json",
    "large": DATA_DIR / "dpo_large.json",
}

MODEL_DIRS = {
    "small": RESULTS_DIR / "small",
    "medium": RESULTS_DIR / "medium",
    "large": RESULTS_DIR / "large",
}
