from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SMT_DIR = ROOT / "smt"
CASE_SPECS_PATH = SMT_DIR / "case_specs.json"
CASES_DIR = SMT_DIR / "cases"

GLOBAL_CONVENTIONS = {
    "days_in_year": "365",
    "exemption_amount": "5050.0",
}

CASE_ASSERTIONS = {
    "case_1": [
        "(assert (= age_individual 17))",
        "(assert (= age_taxpayer 40))",
        "(assert (= rel_child_or_descendant false))",
        "(assert (= rel_sibling_or_descendant true))",
        "(assert (= rel_parent_or_ancestor false))",
        "(assert (= rel_step_parent false))",
        "(assert (= rel_niece_nephew true))",
        "(assert (= rel_aunt_uncle true))",
        "(assert (= rel_in_law false))",
        "(assert (= spouse_of_taxpayer_during_year false))",
        "(assert (= same_abode_entire_year true))",
        "(assert (= household_member_entire_year true))",
        "(assert (= relationship_violates_local_law false))",
        "(assert (= days_same_abode 365))",
        "(assert (= days_with_other_claimant 0))",
        "(assert (= total_support 100.0))",
        "(assert (= support_from_taxpayer 100.0))",
        "(assert (= support_from_taxpayer_as_alimony 0.0))",
        "(assert (= support_from_taxpayer_new_spouse_to_child 0.0))",
        "(assert (= support_from_individual 0.0))",
        "(assert (= filed_joint_return false))",
        "(assert (= refund_only_joint_return false))",
        "(assert (= is_student false))",
        "(assert (= is_disabled false))",
        "(assert (= is_us_resident true))",
        "(assert (= is_resident_of_contiguous_country false))",
        "(assert (= is_adopted_child false))",
        "(assert (= is_us_citizen_or_national_taxpayer true))",
        "(assert (= other_can_claim_qc false))",
        "(assert (= taxpayer_is_parent false))",
        "(assert (= other_claimant_is_parent false))",
        "(assert (= parents_file_joint_return_together false))",
        "(assert (= no_parent_claims_child false))",
        "(assert (= is_qc_of_other_taxpayer false))",
        "(assert (= sheltered_workshop_income_excludable false))",
        "(assert (= multiple_support_no_one_over_half false))",
        "(assert (= multiple_support_group_over_half false))",
        "(assert (= multiple_support_taxpayer_over_10pct false))",
        "(assert (= multiple_support_others_over_10pct_signed false))",
        "(assert (= sheltered_workshop_income 0.0))",
        "(assert (= agi_taxpayer 50000.0))",
        "(assert (= agi_other_claimant 0.0))",
        "(assert (= highest_parent_agi 0.0))",
    ],
    "case_2": [
        "(assert (= age_individual 25))",
        "(assert (= age_taxpayer 50))",
        "(assert (= rel_child_or_descendant true))",
        "(assert (= rel_sibling_or_descendant false))",
        "(assert (= rel_parent_or_ancestor false))",
        "(assert (= rel_step_parent false))",
        "(assert (= rel_niece_nephew false))",
        "(assert (= rel_aunt_uncle false))",
        "(assert (= rel_in_law false))",
        "(assert (= spouse_of_taxpayer_during_year false))",
        "(assert (= same_abode_entire_year false))",
        "(assert (= household_member_entire_year false))",
        "(assert (= relationship_violates_local_law false))",
        "(assert (= days_same_abode 0))",
        "(assert (= days_with_other_claimant 0))",
        "(assert (= filed_joint_return false))",
        "(assert (= refund_only_joint_return false))",
        "(assert (= is_student true))",
        "(assert (= is_disabled false))",
        "(assert (= is_us_resident true))",
        "(assert (= is_resident_of_contiguous_country false))",
        "(assert (= is_adopted_child false))",
        "(assert (= is_us_citizen_or_national_taxpayer true))",
        "(assert (= other_can_claim_qc false))",
        "(assert (= taxpayer_is_parent true))",
        "(assert (= other_claimant_is_parent false))",
        "(assert (= parents_file_joint_return_together false))",
        "(assert (= no_parent_claims_child false))",
        "(assert (= is_qc_of_other_taxpayer false))",
        "(assert (= sheltered_workshop_income_excludable false))",
        "(assert (= multiple_support_no_one_over_half false))",
        "(assert (= multiple_support_group_over_half false))",
        "(assert (= multiple_support_taxpayer_over_10pct false))",
        "(assert (= multiple_support_others_over_10pct_signed false))",
        "(assert (= support_from_taxpayer_as_alimony 0.0))",
        "(assert (= support_from_taxpayer_new_spouse_to_child 0.0))",
        "(assert (= sheltered_workshop_income 0.0))",
        "(assert (= agi_taxpayer 50000.0))",
        "(assert (= agi_other_claimant 0.0))",
        "(assert (= highest_parent_agi 0.0))",
    ],
    "case_3": [
        "(assert (= age_individual 15))",
        "(assert (= age_taxpayer 45))",
        "(assert (= rel_child_or_descendant true))",
        "(assert (= rel_sibling_or_descendant false))",
        "(assert (= rel_parent_or_ancestor false))",
        "(assert (= rel_step_parent false))",
        "(assert (= rel_niece_nephew false))",
        "(assert (= rel_aunt_uncle false))",
        "(assert (= rel_in_law false))",
        "(assert (= spouse_of_taxpayer_during_year false))",
        "(assert (= same_abode_entire_year false))",
        "(assert (= household_member_entire_year false))",
        "(assert (= relationship_violates_local_law false))",
        "(assert (= days_same_abode 183))",
        "(assert (= days_with_other_claimant 0))",
        "(assert (= total_support 100.0))",
        "(assert (= support_from_taxpayer 100.0))",
        "(assert (= support_from_taxpayer_as_alimony 0.0))",
        "(assert (= support_from_taxpayer_new_spouse_to_child 0.0))",
        "(assert (= support_from_individual 0.0))",
        "(assert (= filed_joint_return false))",
        "(assert (= refund_only_joint_return false))",
        "(assert (= is_student false))",
        "(assert (= is_disabled false))",
        "(assert (= is_us_resident true))",
        "(assert (= is_resident_of_contiguous_country false))",
        "(assert (= is_adopted_child false))",
        "(assert (= is_us_citizen_or_national_taxpayer true))",
        "(assert (= other_can_claim_qc false))",
        "(assert (= taxpayer_is_parent true))",
        "(assert (= other_claimant_is_parent false))",
        "(assert (= parents_file_joint_return_together false))",
        "(assert (= no_parent_claims_child false))",
        "(assert (= is_qc_of_other_taxpayer false))",
        "(assert (= sheltered_workshop_income_excludable false))",
        "(assert (= multiple_support_no_one_over_half false))",
        "(assert (= multiple_support_group_over_half false))",
        "(assert (= multiple_support_taxpayer_over_10pct false))",
        "(assert (= multiple_support_others_over_10pct_signed false))",
        "(assert (= sheltered_workshop_income 0.0))",
        "(assert (= agi_taxpayer 50000.0))",
        "(assert (= agi_other_claimant 0.0))",
        "(assert (= highest_parent_agi 0.0))",
    ],
    "case_4": [
        "(assert (= age_individual 45))",
        "(assert (= age_taxpayer 25))",
        "(assert (= rel_child_or_descendant false))",
        "(assert (= rel_sibling_or_descendant false))",
        "(assert (= rel_parent_or_ancestor true))",
        "(assert (= rel_step_parent false))",
        "(assert (= rel_niece_nephew false))",
        "(assert (= rel_aunt_uncle false))",
        "(assert (= rel_in_law false))",
        "(assert (= spouse_of_taxpayer_during_year false))",
        "(assert (= relationship_violates_local_law false))",
        "(assert (= gross_income 5000.0))",
        "(assert (= total_support 100.0))",
        "(assert (= support_from_taxpayer 60.0))",
        "(assert (= support_from_taxpayer_as_alimony 0.0))",
        "(assert (= support_from_taxpayer_new_spouse_to_child 0.0))",
        "(assert (= support_from_individual 40.0))",
        "(assert (= filed_joint_return false))",
        "(assert (= refund_only_joint_return false))",
        "(assert (= is_student false))",
        "(assert (= is_disabled false))",
        "(assert (= is_us_resident true))",
        "(assert (= is_resident_of_contiguous_country false))",
        "(assert (= is_adopted_child false))",
        "(assert (= is_us_citizen_or_national_taxpayer true))",
        "(assert (= is_qc_of_other_taxpayer false))",
        "(assert (= other_can_claim_qc false))",
        "(assert (= taxpayer_is_parent false))",
        "(assert (= other_claimant_is_parent false))",
        "(assert (= parents_file_joint_return_together false))",
        "(assert (= no_parent_claims_child false))",
        "(assert (= sheltered_workshop_income_excludable false))",
        "(assert (= multiple_support_no_one_over_half false))",
        "(assert (= multiple_support_group_over_half false))",
        "(assert (= multiple_support_taxpayer_over_10pct false))",
        "(assert (= multiple_support_others_over_10pct_signed false))",
        "(assert (= sheltered_workshop_income 0.0))",
        "(assert (= agi_taxpayer 50000.0))",
        "(assert (= agi_other_claimant 0.0))",
        "(assert (= highest_parent_agi 0.0))",
    ],
    "case_5": [
        "(assert (= age_individual 19))",
        "(assert (= age_taxpayer 45))",
        "(assert (= rel_child_or_descendant true))",
        "(assert (= rel_sibling_or_descendant false))",
        "(assert (= rel_parent_or_ancestor false))",
        "(assert (= rel_step_parent false))",
        "(assert (= rel_niece_nephew false))",
        "(assert (= rel_aunt_uncle false))",
        "(assert (= rel_in_law false))",
        "(assert (= spouse_of_taxpayer_during_year false))",
        "(assert (= gross_income 8000.0))",
        "(assert (= same_abode_entire_year false))",
        "(assert (= household_member_entire_year false))",
        "(assert (= relationship_violates_local_law false))",
        "(assert (= days_same_abode 183))",
        "(assert (= days_with_other_claimant 0))",
        "(assert (= total_support 100.0))",
        "(assert (= support_from_taxpayer 60.0))",
        "(assert (= support_from_taxpayer_as_alimony 0.0))",
        "(assert (= support_from_taxpayer_new_spouse_to_child 0.0))",
        "(assert (= support_from_individual 40.0))",
        "(assert (= filed_joint_return false))",
        "(assert (= refund_only_joint_return false))",
        "(assert (= is_disabled false))",
        "(assert (= is_us_resident true))",
        "(assert (= is_resident_of_contiguous_country false))",
        "(assert (= is_adopted_child false))",
        "(assert (= is_us_citizen_or_national_taxpayer true))",
        "(assert (= other_can_claim_qc false))",
        "(assert (= taxpayer_is_parent true))",
        "(assert (= other_claimant_is_parent false))",
        "(assert (= parents_file_joint_return_together false))",
        "(assert (= no_parent_claims_child false))",
        "(assert (= is_qc_of_other_taxpayer false))",
        "(assert (= sheltered_workshop_income_excludable false))",
        "(assert (= multiple_support_no_one_over_half false))",
        "(assert (= multiple_support_group_over_half false))",
        "(assert (= multiple_support_taxpayer_over_10pct false))",
        "(assert (= multiple_support_others_over_10pct_signed false))",
        "(assert (= sheltered_workshop_income 0.0))",
        "(assert (= agi_taxpayer 50000.0))",
        "(assert (= agi_other_claimant 0.0))",
        "(assert (= highest_parent_agi 0.0))",
    ],
    "case_6": [
        "(assert (= age_individual 16))",
        "(assert (= age_taxpayer 40))",
        "(assert (= rel_child_or_descendant true))",
        "(assert (= rel_sibling_or_descendant false))",
        "(assert (= rel_parent_or_ancestor false))",
        "(assert (= rel_step_parent false))",
        "(assert (= rel_niece_nephew false))",
        "(assert (= rel_aunt_uncle false))",
        "(assert (= rel_in_law false))",
        "(assert (= spouse_of_taxpayer_during_year false))",
        "(assert (= same_abode_entire_year true))",
        "(assert (= household_member_entire_year true))",
        "(assert (= relationship_violates_local_law false))",
        "(assert (= days_same_abode 365))",
        "(assert (= days_with_other_claimant 0))",
        "(assert (= total_support 100.0))",
        "(assert (= support_from_taxpayer 100.0))",
        "(assert (= support_from_taxpayer_as_alimony 0.0))",
        "(assert (= support_from_taxpayer_new_spouse_to_child 0.0))",
        "(assert (= support_from_individual 0.0))",
        "(assert (= filed_joint_return false))",
        "(assert (= refund_only_joint_return false))",
        "(assert (= is_student false))",
        "(assert (= is_disabled false))",
        "(assert (= is_us_resident true))",
        "(assert (= is_resident_of_contiguous_country false))",
        "(assert (= is_adopted_child false))",
        "(assert (= is_us_citizen_or_national_taxpayer true))",
        "(assert (= other_can_claim_qc false))",
        "(assert (= taxpayer_is_parent false))",
        "(assert (= other_claimant_is_parent false))",
        "(assert (= parents_file_joint_return_together false))",
        "(assert (= no_parent_claims_child false))",
        "(assert (= is_qc_of_other_taxpayer false))",
        "(assert (= sheltered_workshop_income_excludable false))",
        "(assert (= multiple_support_no_one_over_half false))",
        "(assert (= multiple_support_group_over_half false))",
        "(assert (= multiple_support_taxpayer_over_10pct false))",
        "(assert (= multiple_support_others_over_10pct_signed false))",
        "(assert (= sheltered_workshop_income 0.0))",
        "(assert (= agi_taxpayer 50000.0))",
        "(assert (= agi_other_claimant 0.0))",
        "(assert (= highest_parent_agi 0.0))",
    ],
}


def load_case_specs():
    with CASE_SPECS_PATH.open() as fh:
        return json.load(fh)


def render_case(case_spec):
    lines = []
    lines.append(f"; Auto-generated skeleton for {case_spec['id']} ({case_spec['name']})")
    lines.append("; This file is a case-input skeleton only.")
    lines.append("; It does not include the Project 4 rule base and does not run Z3 by itself.")
    lines.append("; Pair this later with project4/PartB/cot.smt or a derived evaluation harness.")
    lines.append("")
    lines.append(f"; Prompt: {case_spec['prompt']}")
    lines.append(f"; Question: {case_spec['question']}")
    lines.append("")
    lines.append("; Global conventions")
    for key, value in GLOBAL_CONVENTIONS.items():
        lines.append(f"(assert (= {key} {value}))")
    lines.append("")
    lines.append("; Auto-rendered assertions from prompt-level facts")
    for assertion in CASE_ASSERTIONS.get(case_spec["id"], []):
        lines.append(assertion)
    lines.append("")
    lines.append("; Explicit facts extracted from the prompt")
    for fact in case_spec["explicit_facts"]:
        lines.append(f"; - {fact}")
    lines.append("")
    lines.append("; Mapping decisions frozen by smt_evaluation_policy.md")
    for item in case_spec["mapping_decisions"]:
        lines.append(f"; - {item}")
    lines.append("")
    lines.append("; Facts intentionally left unconstrained at this stage")
    for item in case_spec["leave_unconstrained"]:
        lines.append(f"; - {item}")
    lines.append("")
    lines.append("; Suggested next-step assertions")
    lines.append("; Replace these comments with concrete SMT assertions once the")
    lines.append("; natural-language facts are committed into the cot.smt vocabulary.")
    lines.append("; Example form:")
    lines.append("; (assert (= age_individual ...))")
    lines.append("; (assert (= rel_child_or_descendant true))")
    lines.append("; (assert (= gross_income ...))")
    lines.append("; (assert (= support_from_taxpayer ...))")
    lines.append("")
    lines.append("; Expected SMT risk")
    lines.append(f"; {case_spec['expected_smt_risk']}")
    lines.append("")
    return "\n".join(lines) + "\n"


def main():
    case_specs = load_case_specs()
    CASES_DIR.mkdir(parents=True, exist_ok=True)

    for case_spec in case_specs:
        output_path = CASES_DIR / f"{case_spec['id']}.smt2"
        output_path.write_text(render_case(case_spec))

    print(f"Wrote {len(case_specs)} skeleton files to {CASES_DIR}")


if __name__ == "__main__":
    main()
