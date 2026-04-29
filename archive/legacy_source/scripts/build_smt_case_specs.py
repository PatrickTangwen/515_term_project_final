from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SMT_DIR = ROOT / "smt"

FACT_PATTERNS_PATH = SMT_DIR / "fact_patterns.json"
FACT_MAPPINGS_PATH = SMT_DIR / "fact_pattern_mappings.json"
OUTPUT_PATH = SMT_DIR / "case_specs.json"


def load_json(path):
    with path.open() as fh:
        return json.load(fh)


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

    return case_specs


def main():
    case_specs = build_case_specs()
    with OUTPUT_PATH.open("w") as fh:
        json.dump(case_specs, fh, indent=2)
        fh.write("\n")

    print(f"Wrote {len(case_specs)} case specs to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
