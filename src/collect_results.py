import json
from datetime import datetime, timezone

from .paths import MODEL_DIRS, RESULTS_DIR, SMT_DIR


EXPERIMENT_FILES = [
    "training_manifest.json",
    "inference_results.json",
    "comparison.json",
    "summary_table.md",
]


def load_json(path):
    with open(path) as fh:
        return json.load(fh)


def collect_final_results():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "results_dir": str(RESULTS_DIR),
        "model_sizes": list(MODEL_DIRS),
        "required_files": EXPERIMENT_FILES,
    }
    with open(RESULTS_DIR / "results_manifest.json", "w") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")

    smt_files = ["smt_verdicts.json", "smt_verdict_summary.md"]
    for filename in smt_files:
        source_path = SMT_DIR / filename
        dest_path = RESULTS_DIR / filename
        dest_path.write_text(source_path.read_text())

    write_final_results_summary()
    print(f"Collected final results in {RESULTS_DIR}")


def model_summary(label):
    comparison = load_json(MODEL_DIRS[label] / "comparison.json")
    determinate = [row for row in comparison if row["smt_verdict"] != "Ambiguous"]
    correct = [row for row in determinate if row["status"] == "Correct"]
    ambiguous = [row for row in comparison if row["smt_verdict"] == "Ambiguous"]
    manifest = load_json(MODEL_DIRS[label] / "training_manifest.json")
    return {
        "label": label,
        "examples": manifest["num_examples"],
        "determinate": len(determinate),
        "correct": len(correct),
        "ambiguous": len(ambiguous),
        "comparison": comparison,
    }


def write_final_results_summary():
    summaries = [model_summary(label) for label in ["small", "medium", "large"]]
    smt_by_id = {row["id"]: row for row in load_json(RESULTS_DIR / "smt_verdicts.json")}

    lines = []
    lines.append("# Final Results Summary")
    lines.append("")
    lines.append("| Model | Training Examples | Determinate SMT Cases | Correct on Determinate Cases | SMT-Ambiguous Cases |")
    lines.append("|---|---:|---:|---:|---:|")
    for summary in summaries:
        lines.append(
            f"| {summary['label']} | {summary['examples']} | {summary['determinate']} | "
            f"{summary['correct']}/{summary['determinate']} | {summary['ambiguous']} |"
        )
    lines.append("")
    lines.append("## Per-case outcome")
    lines.append("")
    lines.append("| Case | Name | SMT Verdict | small | medium | large |")
    lines.append("|---|---|---|---|---|---|")
    rows_by_label = {
        summary["label"]: {row["id"]: row for row in summary["comparison"]}
        for summary in summaries
    }
    for index, case_id in enumerate(sorted(smt_by_id), start=1):
        smt_row = smt_by_id[case_id]
        lines.append(
            f"| {index} | {smt_row['name']} | {smt_row['smt_verdict']} | "
            f"{rows_by_label['small'][case_id]['model_verdict']} | "
            f"{rows_by_label['medium'][case_id]['model_verdict']} | "
            f"{rows_by_label['large'][case_id]['model_verdict']} |"
        )
    lines.append("")
    (RESULTS_DIR / "final_results_summary.md").write_text("\n".join(lines))


if __name__ == "__main__":
    collect_final_results()
