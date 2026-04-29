from __future__ import annotations

import json
from pathlib import Path

from z3 import Solver, sat


ROOT = Path(__file__).resolve().parents[1]
SMT_DIR = ROOT / "smt"
CASES_DIR = SMT_DIR / "cases"
FACT_PATTERNS_PATH = SMT_DIR / "fact_patterns.json"
OUTPUT_PATH = SMT_DIR / "smt_verdicts.json"

COT_PATH = ROOT / "project4" / "PartB" / "cot.smt"
TEST_MARKER = "; TEST 1"


def load_rule_prefix():
    model_text = COT_PATH.read_text()
    if TEST_MARKER not in model_text:
        raise ValueError(f"Could not find {TEST_MARKER!r} in {COT_PATH}")
    return model_text.split(TEST_MARKER, 1)[0].rstrip() + "\n"


def load_fact_patterns():
    with FACT_PATTERNS_PATH.open() as fh:
        return json.load(fh)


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


def main():
    rule_prefix = load_rule_prefix()
    fact_patterns = load_fact_patterns()

    results = []
    for case_record in fact_patterns:
        results.append(evaluate_case(rule_prefix, case_record))

    with OUTPUT_PATH.open("w") as fh:
        json.dump(results, fh, indent=2)
        fh.write("\n")

    for result in results:
        print(f"{result['id']} {result['name']}: {result['smt_verdict']}")
        print(f"  can_be_dependent = {result['can_be_dependent']}")
        print(f"  can_be_not_dependent = {result['can_be_not_dependent']}")

    print()
    print(f"Wrote SMT verdicts to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
