; Auto-generated skeleton for case_4 (Linda)
; This file is a case-input skeleton only.
; It does not include the Project 4 rule base and does not run Z3 by itself.
; Pair this later with smt/cot.smt or a derived evaluation harness.

; Prompt: Linda is 45 years old, lives with her adult daughter, and earned $5,000 this year from part-time work. Her daughter provides more than half of Linda's total support for the year.
; Question: Is Linda a dependent under 26 U.S.C. § 152(a)-(d)?

; Global conventions
(assert (= days_in_year 365))
(assert (= exemption_amount 5050.0))

; Auto-rendered assertions from prompt-level facts
(assert (= age_individual 45))
(assert (= age_taxpayer 25))
(assert (= rel_child_or_descendant false))
(assert (= rel_sibling_or_descendant false))
(assert (= rel_parent_or_ancestor true))
(assert (= rel_step_parent false))
(assert (= rel_niece_nephew false))
(assert (= rel_aunt_uncle false))
(assert (= rel_in_law false))
(assert (= spouse_of_taxpayer_during_year false))
(assert (= relationship_violates_local_law false))
(assert (= gross_income 5000.0))
(assert (= total_support 100.0))
(assert (= support_from_taxpayer 60.0))
(assert (= support_from_taxpayer_as_alimony 0.0))
(assert (= support_from_taxpayer_new_spouse_to_child 0.0))
(assert (= support_from_individual 40.0))
(assert (= filed_joint_return false))
(assert (= refund_only_joint_return false))
(assert (= is_student false))
(assert (= is_disabled false))
(assert (= is_us_resident true))
(assert (= is_resident_of_contiguous_country false))
(assert (= is_adopted_child false))
(assert (= is_us_citizen_or_national_taxpayer true))
(assert (= is_qc_of_other_taxpayer false))
(assert (= other_can_claim_qc false))
(assert (= taxpayer_is_parent false))
(assert (= other_claimant_is_parent false))
(assert (= parents_file_joint_return_together false))
(assert (= no_parent_claims_child false))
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
; - age_individual = 45
; - taxpayer relationship can be encoded as child/descendant path from the daughter's perspective
; - lives with taxpayer
; - gross_income = 5000
; - taxpayer provides more than half of total support

; Mapping decisions frozen by smt/smt_evaluation_policy.md
; - do not use the qualifying-child path because the individual is an adult parent relative to the taxpayer; use qualifying-relative analysis
; - encode gross income exactly at 5000 under the project convention exemption_amount = 5050.0
; - treat the daughter as the intended taxpayer
; - apply second-pass defaults for no joint return, no disability, ordinary domestic residency, and no competing claimant

; Facts intentionally left unconstrained at this stage
; - whether the residence was for the entire year or just more than half
; - joint_return status
; - citizenship or residency facts
; - is_disabled

; Suggested next-step assertions
; Replace these comments with concrete SMT assertions once the
; natural-language facts are committed into the cot.smt vocabulary.
; Example form:
; (assert (= age_individual ...))
; (assert (= rel_child_or_descendant true))
; (assert (= gross_income ...))
; (assert (= support_from_taxpayer ...))

; Expected SMT risk
; Likely a determinate yes under the project exemption convention, assuming no unstated exclusion facts block dependency.

