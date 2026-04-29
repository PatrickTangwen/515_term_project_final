
(set-logic AUFNIRA)
(set-option :produce-models true)

; ============================================================
; 26 U.S.C. §152(a)-(d) dependency model in SMT-LIB / Z3
; Mirrors the earlier Z3 Python encoding.
;
; Notes:
; - §152(b)(1) is modeled as a consequence rule, not part of is_dependent.
; - passes_b2 uses the harmonized "refund-only joint return does not disqualify"
;   approach, consistent with the earlier Python script.
; - §152(c)(4) tie-breaker is encoded in a one-competitor form.
; ============================================================

; -----------------------------
; Primitive input declarations
; -----------------------------

; Relationship / household facts
(declare-const rel_child_or_descendant Bool)
(declare-const rel_sibling_or_descendant Bool)
(declare-const rel_parent_or_ancestor Bool)
(declare-const rel_step_parent Bool)
(declare-const rel_niece_nephew Bool)
(declare-const rel_aunt_uncle Bool)
(declare-const rel_in_law Bool)
(declare-const spouse_of_taxpayer_during_year Bool)
(declare-const household_member_entire_year Bool)
(declare-const relationship_violates_local_law Bool)
(declare-const same_abode_entire_year Bool)

; Personal status
(declare-const is_student Bool)
(declare-const is_disabled Bool)

; Return filing
(declare-const filed_joint_return Bool)
(declare-const refund_only_joint_return Bool)

; Citizenship / residency
(declare-const is_us_citizen_or_national_individual Bool)
(declare-const is_us_resident Bool)
(declare-const is_resident_of_contiguous_country Bool)
(declare-const is_adopted_child Bool)
(declare-const is_us_citizen_or_national_taxpayer Bool)

; Qualifying-child tie-breaker inputs
(declare-const other_can_claim_qc Bool)
(declare-const taxpayer_is_parent Bool)
(declare-const other_claimant_is_parent Bool)
(declare-const parents_file_joint_return_together Bool)
(declare-const no_parent_claims_child Bool)
(declare-const is_qc_of_other_taxpayer Bool)

; Qualifying-relative special rules
(declare-const sheltered_workshop_income_excludable Bool)
(declare-const multiple_support_no_one_over_half Bool)
(declare-const multiple_support_group_over_half Bool)
(declare-const multiple_support_taxpayer_over_10pct Bool)
(declare-const multiple_support_others_over_10pct_signed Bool)

; Integer inputs
(declare-const age_individual Int)
(declare-const age_taxpayer Int)
(declare-const days_in_year Int)
(declare-const days_same_abode Int)
(declare-const days_with_other_claimant Int)

; Real inputs
(declare-const gross_income Real)
(declare-const exemption_amount Real)
(declare-const total_support Real)
(declare-const support_from_taxpayer Real)
(declare-const support_from_taxpayer_as_alimony Real)
(declare-const support_from_taxpayer_new_spouse_to_child Real)
(declare-const support_from_individual Real)
(declare-const sheltered_workshop_income Real)
(declare-const agi_taxpayer Real)
(declare-const agi_other_claimant Real)
(declare-const highest_parent_agi Real)

; -----------------------------
; Domain constraints
; -----------------------------
(assert (>= age_individual 0))
(assert (>= age_taxpayer 0))
(assert (> days_in_year 0))
(assert (>= days_same_abode 0))
(assert (<= days_same_abode days_in_year))
(assert (>= days_with_other_claimant 0))
(assert (<= days_with_other_claimant days_in_year))

(assert (>= gross_income 0.0))
(assert (>= exemption_amount 0.0))
(assert (>= total_support 0.0))
(assert (>= support_from_taxpayer 0.0))
(assert (>= support_from_taxpayer_as_alimony 0.0))
(assert (>= support_from_taxpayer_new_spouse_to_child 0.0))
(assert (>= support_from_individual 0.0))
(assert (>= sheltered_workshop_income 0.0))
(assert (>= agi_taxpayer 0.0))
(assert (>= agi_other_claimant 0.0))
(assert (>= highest_parent_agi 0.0))

; -----------------------------
; Derived legal predicates
; -----------------------------

; §152(b)(2): strict textual rule
(define-fun passes_b2_textual_strict () Bool
  (not filed_joint_return))

; Harmonized version used in final predicate:
; a refund-only joint return does not disqualify
(define-fun passes_b2 () Bool
  (or (not filed_joint_return) refund_only_joint_return))

; §152(b)(3)(A): citizen/national or U.S./contiguous-country resident
(define-fun passes_b3_general () Bool
  (or is_us_citizen_or_national_individual
      is_us_resident
      is_resident_of_contiguous_country))

; §152(b)(3)(B): adopted-child exception
(define-fun adopted_child_exception () Bool
  (and is_adopted_child
       same_abode_entire_year
       household_member_entire_year
       is_us_citizen_or_national_taxpayer))

(define-fun passes_b3 () Bool
  (or passes_b3_general adopted_child_exception))

; -----------------------------
; §152(c): qualifying child
; -----------------------------

; §152(c)(1)(A), §152(c)(2): relationship
(define-fun qc_relationship () Bool
  (or rel_child_or_descendant
      rel_sibling_or_descendant))

; §152(c)(1)(B): same principal place of abode for > half the year
(define-fun qc_same_abode () Bool
  (> (* 2 days_same_abode) days_in_year))

; §152(c)(1)(C), §152(c)(3): age
(define-fun qc_age () Bool
  (or is_disabled
      (and (< age_individual age_taxpayer)
           (or (< age_individual 19)
               (and is_student (< age_individual 24))))))

; §152(c)(1)(D): individual did not provide > half of own support
(define-fun qc_self_support () Bool
  (<= (* 2.0 support_from_individual) total_support))

; §152(c)(1)(E): no joint return, except refund-only joint return
(define-fun qc_joint_return () Bool
  (or (not filed_joint_return) refund_only_joint_return))

(define-fun is_qualifying_child_candidate () Bool
  (and qc_relationship
       qc_same_abode
       qc_age
       qc_self_support
       qc_joint_return))

; §152(c)(4): tie-breaker, one-competitor form
(define-fun wins_qc_tiebreaker () Bool
  (ite (not other_can_claim_qc)
       true
       (or
         ; §152(c)(4)(A)(i): parent beats non-parent
         (and taxpayer_is_parent (not other_claimant_is_parent))

         ; both parents filing jointly together
         (and taxpayer_is_parent
              other_claimant_is_parent
              parents_file_joint_return_together)

         ; §152(c)(4)(B): both parents, not filing jointly:
         ; longer residence wins; tie -> higher AGI
         (and taxpayer_is_parent
              other_claimant_is_parent
              (not parents_file_joint_return_together)
              (or (> days_same_abode days_with_other_claimant)
                  (and (= days_same_abode days_with_other_claimant)
                       (> agi_taxpayer agi_other_claimant))))

         ; §152(c)(4)(A)(ii): if no parent priority, higher AGI
         (and (not taxpayer_is_parent)
              (not other_claimant_is_parent)
              (> agi_taxpayer agi_other_claimant))

         ; §152(c)(4)(C): if no parent claims, non-parent may claim
         ; only if taxpayer AGI > highest parent AGI
         (and (not taxpayer_is_parent)
              other_claimant_is_parent
              no_parent_claims_child
              (> agi_taxpayer highest_parent_agi))
       )))

(define-fun is_qualifying_child () Bool
  (and is_qualifying_child_candidate
       wins_qc_tiebreaker))

; -----------------------------
; §152(d): qualifying relative
; -----------------------------

; §152(d)(2): relationship categories
(define-fun qr_relationship () Bool
  (or rel_child_or_descendant
      rel_sibling_or_descendant
      rel_parent_or_ancestor
      rel_step_parent
      rel_niece_nephew
      rel_aunt_uncle
      rel_in_law
      ; §152(d)(2)(H): same abode + household member, but not spouse
      (and (not spouse_of_taxpayer_during_year)
           same_abode_entire_year
           household_member_entire_year
           (not relationship_violates_local_law))))

; §152(d)(4): sheltered-workshop income exclusion
(define-fun effective_gross_income () Real
  (- gross_income
     (ite sheltered_workshop_income_excludable
          sheltered_workshop_income
          0.0)))

; §152(d)(1)(B): gross income < exemption amount
(define-fun qr_gross_income () Bool
  (< effective_gross_income exemption_amount))

; §152(d)(5)(A): special support rules
(define-fun effective_support_from_taxpayer () Real
  (+ (- support_from_taxpayer support_from_taxpayer_as_alimony)
     support_from_taxpayer_new_spouse_to_child))

; §152(d)(1)(C): taxpayer provides > half of support
(define-fun qr_support_direct () Bool
  (> (* 2.0 effective_support_from_taxpayer) total_support))

; §152(d)(3): multiple support agreement
(define-fun qr_support_multiple () Bool
  (and multiple_support_no_one_over_half
       multiple_support_group_over_half
       multiple_support_taxpayer_over_10pct
       multiple_support_others_over_10pct_signed))

(define-fun qr_support () Bool
  (or qr_support_direct qr_support_multiple))

; §152(d)(1)(D): not a qualifying child of taxpayer or any other taxpayer
(define-fun qr_not_qc_of_anyone () Bool
  (and (not is_qualifying_child)
       (not is_qc_of_other_taxpayer)))

(define-fun is_qualifying_relative () Bool
  (and qr_relationship
       qr_gross_income
       qr_support
       qr_not_qc_of_anyone))

; -----------------------------
; §152(a): final dependent predicate
; -----------------------------
(define-fun is_dependent () Bool
  (and (or is_qualifying_child is_qualifying_relative)
       passes_b2
       passes_b3))

; §152(b)(1): consequence rule only
(define-fun dependent_has_no_dependents_of_own () Bool
  true)

(assert (=> is_dependent dependent_has_no_dependents_of_own))

; ============================================================
; TEST 1
; 16-year-old child, lives with taxpayer full-time, taxpayer
; provides all support, no income, U.S. citizen, no joint return.
; Expect: sat and is_dependent = true
; ============================================================
(push 1)

; Boolean assignments
(assert (= rel_child_or_descendant true))
(assert (= rel_sibling_or_descendant false))
(assert (= rel_parent_or_ancestor false))
(assert (= rel_step_parent false))
(assert (= rel_niece_nephew false))
(assert (= rel_aunt_uncle false))
(assert (= rel_in_law false))
(assert (= spouse_of_taxpayer_during_year false))
(assert (= household_member_entire_year true))
(assert (= relationship_violates_local_law false))
(assert (= same_abode_entire_year true))

(assert (= is_student false))
(assert (= is_disabled false))

(assert (= filed_joint_return false))
(assert (= refund_only_joint_return false))

(assert (= is_us_citizen_or_national_individual true))
(assert (= is_us_resident false))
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

; Integer assignments
(assert (= age_individual 16))
(assert (= age_taxpayer 40))
(assert (= days_in_year 365))
(assert (= days_same_abode 365))
(assert (= days_with_other_claimant 0))

; Real assignments
(assert (= gross_income 0.0))
(assert (= exemption_amount 5000.0))
(assert (= total_support 10000.0))
(assert (= support_from_taxpayer 10000.0))
(assert (= support_from_taxpayer_as_alimony 0.0))
(assert (= support_from_taxpayer_new_spouse_to_child 0.0))
(assert (= support_from_individual 0.0))
(assert (= sheltered_workshop_income 0.0))
(assert (= agi_taxpayer 80000.0))
(assert (= agi_other_claimant 0.0))
(assert (= highest_parent_agi 0.0))

(assert is_dependent)
(check-sat)
(get-value (is_dependent is_qualifying_child is_qualifying_relative))
(pop 1)

; ============================================================
; TEST 2
; 30-year-old non-relative with high income should NOT be a dependent.
; Expect: sat and is_dependent = false
; ============================================================
(push 1)

; Boolean assignments
(assert (= rel_child_or_descendant false))
(assert (= rel_sibling_or_descendant false))
(assert (= rel_parent_or_ancestor false))
(assert (= rel_step_parent false))
(assert (= rel_niece_nephew false))
(assert (= rel_aunt_uncle false))
(assert (= rel_in_law false))
(assert (= spouse_of_taxpayer_during_year false))
(assert (= household_member_entire_year false))
(assert (= relationship_violates_local_law false))
(assert (= same_abode_entire_year false))

(assert (= is_student false))
(assert (= is_disabled false))

(assert (= filed_joint_return false))
(assert (= refund_only_joint_return false))

(assert (= is_us_citizen_or_national_individual true))
(assert (= is_us_resident false))
(assert (= is_resident_of_contiguous_country false))
(assert (= is_adopted_child false))
(assert (= is_us_citizen_or_national_taxpayer true))

(assert (= other_can_claim_qc false))
(assert (= taxpayer_is_parent false))
(assert (= other_claimant_is_parent false))
(assert (= parents_file_joint_return_together false))
(assert (= no_parent_claims_child false))
(assert (= is_qc_of_other_taxpayer false))

(assert (= sheltered_workshop_income_excludable false))
(assert (= multiple_support_no_one_over_half false))
(assert (= multiple_support_group_over_half false))
(assert (= multiple_support_taxpayer_over_10pct false))
(assert (= multiple_support_others_over_10pct_signed false))

; Integer assignments
(assert (= age_individual 30))
(assert (= age_taxpayer 40))
(assert (= days_in_year 365))
(assert (= days_same_abode 0))
(assert (= days_with_other_claimant 0))

; Real assignments
(assert (= gross_income 100000.0))
(assert (= exemption_amount 5000.0))
(assert (= total_support 10000.0))
(assert (= support_from_taxpayer 0.0))
(assert (= support_from_taxpayer_as_alimony 0.0))
(assert (= support_from_taxpayer_new_spouse_to_child 0.0))
(assert (= support_from_individual 10000.0))
(assert (= sheltered_workshop_income 0.0))
(assert (= agi_taxpayer 80000.0))
(assert (= agi_other_claimant 0.0))
(assert (= highest_parent_agi 0.0))

(assert (not is_dependent))
(check-sat)
(get-value (is_dependent is_qualifying_child is_qualifying_relative))
(pop 1)

; ============================================================
; TEST 2B
; Same facts as Test 2, but force is_dependent. Expect: unsat
; ============================================================
(push 1)

; Boolean assignments
(assert (= rel_child_or_descendant false))
(assert (= rel_sibling_or_descendant false))
(assert (= rel_parent_or_ancestor false))
(assert (= rel_step_parent false))
(assert (= rel_niece_nephew false))
(assert (= rel_aunt_uncle false))
(assert (= rel_in_law false))
(assert (= spouse_of_taxpayer_during_year false))
(assert (= household_member_entire_year false))
(assert (= relationship_violates_local_law false))
(assert (= same_abode_entire_year false))

(assert (= is_student false))
(assert (= is_disabled false))

(assert (= filed_joint_return false))
(assert (= refund_only_joint_return false))

(assert (= is_us_citizen_or_national_individual true))
(assert (= is_us_resident false))
(assert (= is_resident_of_contiguous_country false))
(assert (= is_adopted_child false))
(assert (= is_us_citizen_or_national_taxpayer true))

(assert (= other_can_claim_qc false))
(assert (= taxpayer_is_parent false))
(assert (= other_claimant_is_parent false))
(assert (= parents_file_joint_return_together false))
(assert (= no_parent_claims_child false))
(assert (= is_qc_of_other_taxpayer false))

(assert (= sheltered_workshop_income_excludable false))
(assert (= multiple_support_no_one_over_half false))
(assert (= multiple_support_group_over_half false))
(assert (= multiple_support_taxpayer_over_10pct false))
(assert (= multiple_support_others_over_10pct_signed false))

; Integer assignments
(assert (= age_individual 30))
(assert (= age_taxpayer 40))
(assert (= days_in_year 365))
(assert (= days_same_abode 0))
(assert (= days_with_other_claimant 0))

; Real assignments
(assert (= gross_income 100000.0))
(assert (= exemption_amount 5000.0))
(assert (= total_support 10000.0))
(assert (= support_from_taxpayer 0.0))
(assert (= support_from_taxpayer_as_alimony 0.0))
(assert (= support_from_taxpayer_new_spouse_to_child 0.0))
(assert (= support_from_individual 10000.0))
(assert (= sheltered_workshop_income 0.0))
(assert (= agi_taxpayer 80000.0))
(assert (= agi_other_claimant 0.0))
(assert (= highest_parent_agi 0.0))

(assert is_dependent)
(check-sat)
(pop 1)
