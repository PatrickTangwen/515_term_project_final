import argparse
import json
from pathlib import Path

from .paths import SMT_DIR


DEFAULT_SMT_VERDICTS = SMT_DIR / "smt_verdicts.json"


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-results", required=True)
    return parser.parse_args()


def load_json(path):
    with open(path) as fh:
        return json.load(fh)


def status_from_pair(model_verdict, smt_verdict):
    if smt_verdict == "Ambiguous":
        return "Ambiguous"
    if model_verdict == smt_verdict:
        return "Correct"
    return "Error"


def build_rows(model_results, smt_verdicts):
    smt_by_id = {row["id"]: row for row in smt_verdicts}
    rows = []

    for model_row in model_results:
        case_id = model_row["id"]
        smt_row = smt_by_id[case_id]
        rows.append(
            {
                "id": case_id,
                "name": model_row["name"],
                "model_output": model_row["raw_output"],
                "model_verdict": model_row["normalized_verdict"],
                "smt_verdict": smt_row["smt_verdict"],
                "status": status_from_pair(
                    model_row["normalized_verdict"], smt_row["smt_verdict"]
                ),
            }
        )

    return rows


def write_markdown(path, label, rows):
    lines = []
    lines.append(f"# Summary Table: {label}")
    lines.append("")
    lines.append("| Fact Pattern | Name | Model Output | SMT Verdict | Status |")
    lines.append("|---|---|---|---|---|")
    for index, row in enumerate(rows, start=1):
        lines.append(
            f"| Case {index} | {row['name']} | {row['model_verdict']} | "
            f"{row['smt_verdict']} | {row['status']} |"
        )
    lines.append("")

    with open(path, "w") as fh:
        fh.write("\n".join(lines))


def compare_against_smt(model_results_path, smt_verdicts_path=DEFAULT_SMT_VERDICTS):
    model_results = load_json(model_results_path)
    smt_verdicts = load_json(smt_verdicts_path)
    rows = build_rows(model_results, smt_verdicts)

    model_results_path = Path(model_results_path)
    output_dir = model_results_path.parent
    output_json = output_dir / "comparison.json"
    output_md = output_dir / "summary_table.md"
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_md.parent.mkdir(parents=True, exist_ok=True)

    with open(output_json, "w") as fh:
        json.dump(rows, fh, indent=2)
        fh.write("\n")

    write_markdown(output_md, output_dir.name, rows)
    print(f"Wrote comparison JSON to {output_json}")
    print(f"Wrote summary markdown to {output_md}")
    return rows


def main():
    args = parse_args()
    compare_against_smt(args.model_results)


if __name__ == "__main__":
    main()
