; Auto-generated skeleton for case_3 (James)
; This file is a case-input skeleton only.
; It does not include the Project 4 rule base and does not run Z3 by itself.
; Pair this later with smt/cot.smt or a derived evaluation harness.

; Prompt: James is 15 years old and lives with his parents during the school year, but spends summers with his grandparents. His parents claim him on their taxes and provide all of his financial support.
; Question: Is James a dependent under 26 U.S.C. § 152(a)-(d)?

; Global conventions
(assert (= days_in_year 365))
(assert (= exemption_amount 5050.0))

; Auto-rendered assertions from prompt-level facts
(assert (= age_individual 15))
(assert (= age_taxpayer 45))
(assert (= rel_child_or_descendant true))
(assert (= rel_sibling_or_descendant false))
(assert (= rel_parent_or_ancestor false))
(assert (= rel_step_parent false))
(assert (= rel_niece_nephew false))
(assert (= rel_aunt_uncle false))
(assert (= rel_in_law false))
(assert (= spouse_of_taxpayer_during_year false))
(assert (= same_abode_entire_year false))
(assert (= household_member_entire_year false))
(assert (= relationship_violates_local_law false))
(assert (= days_same_abode 183))
(assert (= days_with_other_claimant 0))
(assert (= total_support 100.0))
(assert (= support_from_taxpayer 100.0))
(assert (= support_from_taxpayer_as_alimony 0.0))
(assert (= support_from_taxpayer_new_spouse_to_child 0.0))
(assert (= support_from_individual 0.0))
(assert (= filed_joint_return false))
(assert (= refund_only_joint_return false))
(assert (= is_student false))
(assert (= is_disabled false))
(assert (= is_us_resident true))
(assert (= is_resident_of_contiguous_country false))
(assert (= is_adopted_child false))
(assert (= is_us_citizen_or_national_taxpayer true))
(assert (= other_can_claim_qc false))
(assert (= taxpayer_is_parent true))
(assert (= other_claimant_is_parent false))
(assert (= parents_file_joint_return_together false))
(assert (= no_parent_claims_child false))
(assert (= is_qc_of_other_taxpayer false))
(assert (= sheltered_workshop_income_excludable false))
(assert (= multiple_support_no_one_over_half false))
(assert (= multiple_support_group_over_half false))
(assert (= multiple_support_taxpayer_over_10pct false))
(assert (= multiple_support_others_over_10pct_signed false))
(assert (= sheltered_workshop_income 0.0))
(assert (= agi_taxpayer 50000.0))
(assert (= agi_other_claimant 0.0))
(assert (= highest_parent_agi 0.0))

; Explicit facts extracted from the prompt
; - age_individual = 15
; - taxpayer relationship can be encoded as child if evaluating a parent claimant
; - same-abode with parents for more than half the year
; - parents provide all support

; Mapping decisions frozen by smt/smt_evaluation_policy.md
; - map 'during the school year, summers elsewhere' to more-than-half-year same-abode rather than full-year same-abode
; - encode support facts so individual does not provide over one-half of own support
; - treat the parent claimant as the intended taxpayer because the prompt says his parents claim him
; - apply second-pass defaults for no joint return, no disability, and ordinary domestic residency

; Facts intentionally left unconstrained at this stage
; - is_student
; - is_disabled
; - joint_return status
; - citizenship or residency facts

; Suggested next-step assertions
; Replace these comments with concrete SMT assertions once the
; natural-language facts are committed into the cot.smt vocabulary.
; Example form:
; (assert (= age_individual ...))
; (assert (= rel_child_or_descendant true))
; (assert (= gross_income ...))
; (assert (= support_from_taxpayer ...))

; Expected SMT risk
; Probably a determinate yes if unstated exclusion facts are filled favorably or left unconstrained, but still sensitive to missing joint-return and citizenship inputs.

