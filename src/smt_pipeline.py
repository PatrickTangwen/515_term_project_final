import argparse
import json
from pathlib import Path

from z3 import Solver, sat

from .paths import RESULTS_DIR, SMT_DIR
from .smt_case_assertions import render_case


FACT_PATTERNS_PATH = SMT_DIR / "fact_patterns.json"
FACT_MAPPINGS_PATH = SMT_DIR / "fact_pattern_mappings.json"
CASE_SPECS_PATH = SMT_DIR / "case_specs.json"
CASES_DIR = SMT_DIR / "cases"
COT_PATH = SMT_DIR / "cot.smt"
SMT_VERDICTS_PATH = SMT_DIR / "smt_verdicts.json"
SMT_SUMMARY_PATH = SMT_DIR / "smt_verdict_summary.md"
TEST_MARKER = "; TEST 1"


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["build", "render", "evaluate", "all"])
    return parser.parse_args()


def load_json(path):
    with open(path) as fh:
        return json.load(fh)


def write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def build_case_specs():
    fact_patterns = load_json(FACT_PATTERNS_PATH)
    fact_mappings = load_json(FACT_MAPPINGS_PATH)

    patterns_by_id = {}
    for item in fact_patterns:
        case_id = item["id"]
        if case_id in patterns_by_id:
            raise ValueError(f"Duplicate fact-pattern id: {case_id}")
        patterns_by_id[case_id] = item

    mappings_by_id = {}
    for item in fact_mappings:
        case_id = item["id"]
        if case_id in mappings_by_id:
            raise ValueError(f"Duplicate mapping id: {case_id}")
        mappings_by_id[case_id] = item

    if set(patterns_by_id) != set(mappings_by_id):
        missing_from_mappings = sorted(set(patterns_by_id) - set(mappings_by_id))
        missing_from_patterns = sorted(set(mappings_by_id) - set(patterns_by_id))
        raise ValueError(
            "Fact-pattern ids and mapping ids do not match: "
            f"missing_from_mappings={missing_from_mappings}, "
            f"missing_from_patterns={missing_from_patterns}"
        )

    case_specs = []
    for case_id in sorted(patterns_by_id):
        pattern = patterns_by_id[case_id]
        mapping = mappings_by_id[case_id]

        if pattern["name"] != mapping["name"]:
            raise ValueError(
                f"Name mismatch for {case_id}: "
                f"{pattern['name']!r} vs {mapping['name']!r}"
            )

        case_specs.append(
            {
                "id": case_id,
                "name": pattern["name"],
                "prompt": pattern["prompt"],
                "question": pattern["question"],
                "summary": mapping["summary"],
                "explicit_facts": mapping["explicit_facts"],
                "mapping_decisions": mapping["mapping_decisions"],
                "leave_unconstrained": mapping["leave_unconstrained"],
                "expected_smt_risk": mapping["expected_smt_risk"],
            }
        )

    write_json(CASE_SPECS_PATH, case_specs)
    print(f"Wrote {len(case_specs)} case specs to {CASE_SPECS_PATH}")
    return case_specs


def render_case_files():
    case_specs = load_json(CASE_SPECS_PATH)
    CASES_DIR.mkdir(parents=True, exist_ok=True)

    for case_spec in case_specs:
        output_path = CASES_DIR / f"{case_spec['id']}.smt2"
        output_path.write_text(render_case(case_spec))

    print(f"Wrote {len(case_specs)} case files to {CASES_DIR}")
    return [CASES_DIR / f"{case_spec['id']}.smt2" for case_spec in case_specs]


def load_rule_prefix():
    model_text = COT_PATH.read_text()
    if TEST_MARKER not in model_text:
        raise ValueError(f"Could not find {TEST_MARKER!r} in {COT_PATH}")
    return model_text.split(TEST_MARKER, 1)[0].rstrip() + "\n"


def check_formula(base_text, case_text, formula):
    solver = Solver()
    solver.from_string(base_text + "\n" + case_text + f"\n(assert {formula})\n")
    return solver.check() == sat


def verdict_from_pair(can_be_dependent, can_be_not_dependent):
    if can_be_dependent and not can_be_not_dependent:
        return "Yes"
    if not can_be_dependent and can_be_not_dependent:
        return "No"
    if can_be_dependent and can_be_not_dependent:
        return "Ambiguous"
    return "EncodingError"


def evaluate_case(rule_prefix, case_record):
    case_path = CASES_DIR / f"{case_record['id']}.smt2"
    case_text = case_path.read_text()

    can_be_dependent = check_formula(rule_prefix, case_text, "is_dependent")
    can_be_not_dependent = check_formula(rule_prefix, case_text, "(not is_dependent)")
    verdict = verdict_from_pair(can_be_dependent, can_be_not_dependent)

    return {
        "id": case_record["id"],
        "name": case_record["name"],
        "case_file": str(case_path),
        "can_be_dependent": can_be_dependent,
        "can_be_not_dependent": can_be_not_dependent,
        "smt_verdict": verdict,
    }


def write_smt_summary(results):
    lines = []
    lines.append("# SMT Verdict Summary")
    lines.append("")
    lines.append(
        "This file records the current SMT-only verdicts produced from `smt/cot.smt` "
        "and the six rendered case files."
    )
    lines.append("")
    lines.append("| Case | Name | SMT Verdict |")
    lines.append("|---|---|---|")
    for result in results:
        lines.append(f"| {result['id']} | {result['name']} | {result['smt_verdict']} |")
    lines.append("")
    lines.append("## Ambiguity policy")
    lines.append("")
    lines.append(
        "`Ambiguous` means both `is_dependent` and `(not is_dependent)` remain "
        "satisfiable because outcome-sensitive facts are intentionally unconstrained."
    )
    lines.append("")
    SMT_SUMMARY_PATH.write_text("\n".join(lines))


def evaluate_smt_cases():
    rule_prefix = load_rule_prefix()
    fact_patterns = load_json(FACT_PATTERNS_PATH)

    results = []
    for case_record in fact_patterns:
        results.append(evaluate_case(rule_prefix, case_record))

    write_json(SMT_VERDICTS_PATH, results)
    write_smt_summary(results)

    for result in results:
        print(f"{result['id']} {result['name']}: {result['smt_verdict']}")
        print(f"  can_be_dependent = {result['can_be_dependent']}")
        print(f"  can_be_not_dependent = {result['can_be_not_dependent']}")

    print()
    print(f"Wrote SMT verdicts to {SMT_VERDICTS_PATH}")
    print(f"Wrote SMT summary to {SMT_SUMMARY_PATH}")
    return results


def rebuild_smt_artifacts():
    build_case_specs()
    render_case_files()
    return evaluate_smt_cases()


def copy_smt_results_to_results_dir():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    verdicts_dest = RESULTS_DIR / "smt_verdicts.json"
    summary_dest = RESULTS_DIR / "smt_verdict_summary.md"
    verdicts_dest.write_text(SMT_VERDICTS_PATH.read_text())
    summary_dest.write_text(SMT_SUMMARY_PATH.read_text())
    return verdicts_dest, summary_dest


def main():
    args = parse_args()
    if args.step == "build":
        build_case_specs()
    elif args.step == "render":
        render_case_files()
    elif args.step == "evaluate":
        evaluate_smt_cases()
    else:
        rebuild_smt_artifacts()


if __name__ == "__main__":
    main()
