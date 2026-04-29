; Auto-generated skeleton for case_2 (Maria)
; This file is a case-input skeleton only.
; It does not include the Project 4 rule base and does not run Z3 by itself.
; Pair this later with smt/cot.smt or a derived evaluation harness.

; Prompt: Maria is a 25-year-old graduate student who lives in university housing. Her parents pay her tuition but she covers all other living expenses through a graduate stipend.
; Question: Is Maria a dependent under 26 U.S.C. § 152(a)-(d)?

; Global conventions
(assert (= days_in_year 365))
(assert (= exemption_amount 5050.0))

; Auto-rendered assertions from prompt-level facts
(assert (= age_individual 25))
(assert (= age_taxpayer 50))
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
(assert (= days_same_abode 0))
(assert (= days_with_other_claimant 0))
(assert (= filed_joint_return false))
(assert (= refund_only_joint_return false))
(assert (= is_student true))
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
(assert (= support_from_taxpayer_as_alimony 0.0))
(assert (= support_from_taxpayer_new_spouse_to_child 0.0))
(assert (= sheltered_workshop_income 0.0))
(assert (= agi_taxpayer 50000.0))
(assert (= agi_other_claimant 0.0))
(assert (= highest_parent_agi 0.0))

; Explicit facts extracted from the prompt
; - age_individual = 25
; - is a student in ordinary language
; - lives in university housing rather than with parents
; - parents pay tuition
; - individual covers all other living expenses through a stipend

; Mapping decisions frozen by smt/smt_evaluation_policy.md
; - do not encode same-abode with parents as true
; - treat the age as too old for the student-under-24 qualifying-child rule regardless of student status
; - do not invent a numeric gross-income figure from the stipend unless later needed by a documented convention

; Facts intentionally left unconstrained at this stage
; - exact gross_income
; - exact support totals
; - joint_return status
; - citizenship or residency facts
; - whether tuition alone exceeds one-half of total support

; Suggested next-step assertions
; Replace these comments with concrete SMT assertions once the
; natural-language facts are committed into the cot.smt vocabulary.
; Example form:
; (assert (= age_individual ...))
; (assert (= rel_child_or_descendant true))
; (assert (= gross_income ...))
; (assert (= support_from_taxpayer ...))

; Expected SMT risk
; Likely ambiguous unless support and income details are concretized, because the qualifying-relative path depends on exact totals.

