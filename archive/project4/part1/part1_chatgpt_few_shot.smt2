(set-logic QF_LIRA)

; ============================================================
; Test 1: should be SAT and is_dependent = true
; 10-year-old child of taxpayer, lives with taxpayer all year,
; taxpayer provides all support, no income, U.S. citizen,
; no joint return.
; ============================================================

(push)

; ---------- Declarations ----------
(declare-fun t1_taxpayer_age () Int)
(declare-fun t1_individual_age () Int)
(declare-fun t1_gross_income () Int)
(declare-fun t1_exemption_amount () Int)

(declare-fun t1_taxpayer_support_ratio () Real)
(declare-fun t1_individual_self_support_ratio () Real)

(declare-fun t1_same_abode_more_than_half_year () Bool)
(declare-fun t1_same_abode_entire_year () Bool)
(declare-fun t1_member_of_household () Bool)

(declare-fun t1_is_student () Bool)
(declare-fun t1_is_permanently_totally_disabled () Bool)

(declare-fun t1_filed_joint_return () Bool)
(declare-fun t1_joint_return_only_for_refund () Bool)

(declare-fun t1_is_us_citizen () Bool)
(declare-fun t1_is_us_national () Bool)
(declare-fun t1_is_us_resident () Bool)
(declare-fun t1_is_resident_of_contiguous_country () Bool)

(declare-fun t1_taxpayer_is_us_citizen () Bool)
(declare-fun t1_taxpayer_is_us_national () Bool)

(declare-fun t1_is_adopted_child_within_152f1B () Bool)

(declare-fun t1_is_child_of_taxpayer () Bool)
(declare-fun t1_is_descendant_of_child_of_taxpayer () Bool)
(declare-fun t1_is_sibling_of_taxpayer () Bool)
(declare-fun t1_is_descendant_of_sibling_of_taxpayer () Bool)

(declare-fun t1_is_stepbrother_or_stepsister () Bool)
(declare-fun t1_is_parent_or_ancestor () Bool)
(declare-fun t1_is_stepfather_or_stepmother () Bool)
(declare-fun t1_is_niece_or_nephew () Bool)
(declare-fun t1_is_aunt_or_uncle () Bool)
(declare-fun t1_is_in_law () Bool)
(declare-fun t1_is_spouse_of_taxpayer () Bool)

(declare-fun t1_is_qualifying_child_of_another_taxpayer () Bool)
(declare-fun t1_has_own_dependents () Bool)

; ---------- Derived predicates ----------
; §152(c)(2): qualifying-child relationship list
(define-fun t1_qc_relationship_test () Bool
  (or
    t1_is_child_of_taxpayer
    t1_is_descendant_of_child_of_taxpayer
    t1_is_sibling_of_taxpayer
    t1_is_descendant_of_sibling_of_taxpayer))

; §152(c)(1)(B): same principal place of abode for more than half the year
(define-fun t1_qc_residency_test () Bool
  t1_same_abode_more_than_half_year)

; §152(c)(3)(A)-(B): age requirements, with disability exception
(define-fun t1_qc_age_test () Bool
  (or
    t1_is_permanently_totally_disabled
    (and
      (< t1_individual_age t1_taxpayer_age)
      (or
        (< t1_individual_age 19)
        (and t1_is_student (< t1_individual_age 24))))))

; §152(c)(1)(D): individual did not provide over one-half of own support
(define-fun t1_qc_self_support_test () Bool
  (<= t1_individual_self_support_ratio (/ 1 2)))

; §152(c)(1)(E): no joint return, except return only for refund
(define-fun t1_qc_joint_return_test () Bool
  (or
    (not t1_filed_joint_return)
    t1_joint_return_only_for_refund))

; §152(c)(1): qualifying child
(define-fun t1_is_qualifying_child () Bool
  (and
    t1_qc_relationship_test
    t1_qc_residency_test
    t1_qc_age_test
    t1_qc_self_support_test
    t1_qc_joint_return_test))

; §152(d)(2)(A)-(H): qualifying-relative relationship list
(define-fun t1_qr_relationship_test () Bool
  (or
    t1_is_child_of_taxpayer
    t1_is_descendant_of_child_of_taxpayer
    t1_is_sibling_of_taxpayer
    t1_is_stepbrother_or_stepsister
    t1_is_parent_or_ancestor
    t1_is_stepfather_or_stepmother
    t1_is_niece_or_nephew
    t1_is_aunt_or_uncle
    t1_is_in_law
    (and
      t1_same_abode_entire_year
      t1_member_of_household
      (not t1_is_spouse_of_taxpayer))))

; §152(d)(1)(B): gross income below exemption amount
(define-fun t1_qr_gross_income_test () Bool
  (< t1_gross_income t1_exemption_amount))

; §152(d)(1)(C): taxpayer provides over one-half of support
(define-fun t1_qr_support_test () Bool
  (> t1_taxpayer_support_ratio (/ 1 2)))

; §152(d)(1)(D): not a qualifying child of this or any other taxpayer
(define-fun t1_qr_not_qc_test () Bool
  (and
    (not t1_is_qualifying_child)
    (not t1_is_qualifying_child_of_another_taxpayer)))

; §152(d)(1): qualifying relative
(define-fun t1_is_qualifying_relative () Bool
  (and
    t1_qr_relationship_test
    t1_qr_gross_income_test
    t1_qr_support_test
    t1_qr_not_qc_test))

; §152(b)(3)(A)-(B): citizenship/residency requirement with adopted-child exception
(define-fun t1_passes_citizenship_test () Bool
  (or
    t1_is_us_citizen
    t1_is_us_national
    t1_is_us_resident
    t1_is_resident_of_contiguous_country
    (and
      t1_is_adopted_child_within_152f1B
      t1_same_abode_entire_year
      t1_member_of_household
      (or t1_taxpayer_is_us_citizen t1_taxpayer_is_us_national))))

; §152(a): dependent means qualifying child or qualifying relative
(define-fun t1_base_dependent_under_152a () Bool
  (or
    t1_is_qualifying_child
    t1_is_qualifying_relative))

; Final dependent predicate (mirrors prior Python model)
; §152(a) + §152(b)(2) + §152(b)(3)
(define-fun t1_is_dependent () Bool
  (and
    t1_base_dependent_under_152a
    (not t1_filed_joint_return)
    t1_passes_citizenship_test))

; §152(b)(1): a dependent is treated as having no dependents
(assert (=> t1_is_dependent (not t1_has_own_dependents)))

; ---------- Sanity/domain constraints ----------
(assert (>= t1_taxpayer_age 0))
(assert (>= t1_individual_age 0))
(assert (>= t1_gross_income 0))
(assert (>= t1_exemption_amount 0))

(assert (>= t1_taxpayer_support_ratio 0.0))
(assert (<= t1_taxpayer_support_ratio 1.0))
(assert (>= t1_individual_self_support_ratio 0.0))
(assert (<= t1_individual_self_support_ratio 1.0))

(assert (=> t1_same_abode_entire_year t1_same_abode_more_than_half_year))

; ---------- Test 1 facts ----------
(assert (= t1_taxpayer_age 35))
(assert (= t1_individual_age 10))
(assert (= t1_gross_income 0))
(assert (= t1_exemption_amount 5000))
(assert (= t1_taxpayer_support_ratio 1.0))
(assert (= t1_individual_self_support_ratio 0.0))

(assert t1_same_abode_more_than_half_year)
(assert t1_same_abode_entire_year)
(assert t1_member_of_household)

(assert t1_is_child_of_taxpayer)

(assert t1_is_us_citizen)
(assert t1_taxpayer_is_us_citizen)

; all others false unless needed
(assert (not t1_is_descendant_of_child_of_taxpayer))
(assert (not t1_is_sibling_of_taxpayer))
(assert (not t1_is_descendant_of_sibling_of_taxpayer))
(assert (not t1_is_stepbrother_or_stepsister))
(assert (not t1_is_parent_or_ancestor))
(assert (not t1_is_stepfather_or_stepmother))
(assert (not t1_is_niece_or_nephew))
(assert (not t1_is_aunt_or_uncle))
(assert (not t1_is_in_law))
(assert (not t1_is_spouse_of_taxpayer))
(assert (not t1_is_adopted_child_within_152f1B))
(assert (not t1_is_qualifying_child_of_another_taxpayer))
(assert (not t1_is_us_national))
(assert (not t1_is_us_resident))
(assert (not t1_is_resident_of_contiguous_country))
(assert (not t1_taxpayer_is_us_national))
(assert (not t1_is_student))
(assert (not t1_is_permanently_totally_disabled))
(assert (not t1_filed_joint_return))
(assert (not t1_joint_return_only_for_refund))
(assert (not t1_has_own_dependents))

; Expected outcome
(assert t1_is_dependent)

(check-sat)
(get-value (
  t1_is_qualifying_child
  t1_is_qualifying_relative
  t1_is_dependent
))

(pop)

; ============================================================
; Test 2: should be SAT and is_dependent = false
; 40-year-old unrelated individual, income $80,000,
; does not live with taxpayer, taxpayer provides no support.
; ============================================================

(push)

; ---------- Declarations ----------
(declare-fun t2_taxpayer_age () Int)
(declare-fun t2_individual_age () Int)
(declare-fun t2_gross_income () Int)
(declare-fun t2_exemption_amount () Int)

(declare-fun t2_taxpayer_support_ratio () Real)
(declare-fun t2_individual_self_support_ratio () Real)

(declare-fun t2_same_abode_more_than_half_year () Bool)
(declare-fun t2_same_abode_entire_year () Bool)
(declare-fun t2_member_of_household () Bool)

(declare-fun t2_is_student () Bool)
(declare-fun t2_is_permanently_totally_disabled () Bool)

(declare-fun t2_filed_joint_return () Bool)
(declare-fun t2_joint_return_only_for_refund () Bool)

(declare-fun t2_is_us_citizen () Bool)
(declare-fun t2_is_us_national () Bool)
(declare-fun t2_is_us_resident () Bool)
(declare-fun t2_is_resident_of_contiguous_country () Bool)

(declare-fun t2_taxpayer_is_us_citizen () Bool)
(declare-fun t2_taxpayer_is_us_national () Bool)

(declare-fun t2_is_adopted_child_within_152f1B () Bool)

(declare-fun t2_is_child_of_taxpayer () Bool)
(declare-fun t2_is_descendant_of_child_of_taxpayer () Bool)
(declare-fun t2_is_sibling_of_taxpayer () Bool)
(declare-fun t2_is_descendant_of_sibling_of_taxpayer () Bool)

(declare-fun t2_is_stepbrother_or_stepsister () Bool)
(declare-fun t2_is_parent_or_ancestor () Bool)
(declare-fun t2_is_stepfather_or_stepmother () Bool)
(declare-fun t2_is_niece_or_nephew () Bool)
(declare-fun t2_is_aunt_or_uncle () Bool)
(declare-fun t2_is_in_law () Bool)
(declare-fun t2_is_spouse_of_taxpayer () Bool)

(declare-fun t2_is_qualifying_child_of_another_taxpayer () Bool)
(declare-fun t2_has_own_dependents () Bool)

; ---------- Derived predicates ----------
(define-fun t2_qc_relationship_test () Bool
  (or
    t2_is_child_of_taxpayer
    t2_is_descendant_of_child_of_taxpayer
    t2_is_sibling_of_taxpayer
    t2_is_descendant_of_sibling_of_taxpayer))

(define-fun t2_qc_residency_test () Bool
  t2_same_abode_more_than_half_year)

(define-fun t2_qc_age_test () Bool
  (or
    t2_is_permanently_totally_disabled
    (and
      (< t2_individual_age t2_taxpayer_age)
      (or
        (< t2_individual_age 19)
        (and t2_is_student (< t2_individual_age 24))))))

(define-fun t2_qc_self_support_test () Bool
  (<= t2_individual_self_support_ratio (/ 1 2)))

(define-fun t2_qc_joint_return_test () Bool
  (or
    (not t2_filed_joint_return)
    t2_joint_return_only_for_refund))

(define-fun t2_is_qualifying_child () Bool
  (and
    t2_qc_relationship_test
    t2_qc_residency_test
    t2_qc_age_test
    t2_qc_self_support_test
    t2_qc_joint_return_test))

(define-fun t2_qr_relationship_test () Bool
  (or
    t2_is_child_of_taxpayer
    t2_is_descendant_of_child_of_taxpayer
    t2_is_sibling_of_taxpayer
    t2_is_stepbrother_or_stepsister
    t2_is_parent_or_ancestor
    t2_is_stepfather_or_stepmother
    t2_is_niece_or_nephew
    t2_is_aunt_or_uncle
    t2_is_in_law
    (and
      t2_same_abode_entire_year
      t2_member_of_household
      (not t2_is_spouse_of_taxpayer))))

(define-fun t2_qr_gross_income_test () Bool
  (< t2_gross_income t2_exemption_amount))

(define-fun t2_qr_support_test () Bool
  (> t2_taxpayer_support_ratio (/ 1 2)))

(define-fun t2_qr_not_qc_test () Bool
  (and
    (not t2_is_qualifying_child)
    (not t2_is_qualifying_child_of_another_taxpayer)))

(define-fun t2_is_qualifying_relative () Bool
  (and
    t2_qr_relationship_test
    t2_qr_gross_income_test
    t2_qr_support_test
    t2_qr_not_qc_test))

(define-fun t2_passes_citizenship_test () Bool
  (or
    t2_is_us_citizen
    t2_is_us_national
    t2_is_us_resident
    t2_is_resident_of_contiguous_country
    (and
      t2_is_adopted_child_within_152f1B
      t2_same_abode_entire_year
      t2_member_of_household
      (or t2_taxpayer_is_us_citizen t2_taxpayer_is_us_national))))

(define-fun t2_base_dependent_under_152a () Bool
  (or
    t2_is_qualifying_child
    t2_is_qualifying_relative))

(define-fun t2_is_dependent () Bool
  (and
    t2_base_dependent_under_152a
    (not t2_filed_joint_return)
    t2_passes_citizenship_test))

(assert (=> t2_is_dependent (not t2_has_own_dependents)))

; ---------- Sanity/domain constraints ----------
(assert (>= t2_taxpayer_age 0))
(assert (>= t2_individual_age 0))
(assert (>= t2_gross_income 0))
(assert (>= t2_exemption_amount 0))

(assert (>= t2_taxpayer_support_ratio 0.0))
(assert (<= t2_taxpayer_support_ratio 1.0))
(assert (>= t2_individual_self_support_ratio 0.0))
(assert (<= t2_individual_self_support_ratio 1.0))

(assert (=> t2_same_abode_entire_year t2_same_abode_more_than_half_year))

; ---------- Test 2 facts ----------
(assert (= t2_taxpayer_age 50))
(assert (= t2_individual_age 40))
(assert (= t2_gross_income 80000))
(assert (= t2_exemption_amount 5000))
(assert (= t2_taxpayer_support_ratio 0.0))
(assert (= t2_individual_self_support_ratio 1.0))

(assert t2_is_us_citizen)
(assert t2_taxpayer_is_us_citizen)

(assert (not t2_is_child_of_taxpayer))
(assert (not t2_is_descendant_of_child_of_taxpayer))
(assert (not t2_is_sibling_of_taxpayer))
(assert (not t2_is_descendant_of_sibling_of_taxpayer))
(assert (not t2_is_stepbrother_or_stepsister))
(assert (not t2_is_parent_or_ancestor))
(assert (not t2_is_stepfather_or_stepmother))
(assert (not t2_is_niece_or_nephew))
(assert (not t2_is_aunt_or_uncle))
(assert (not t2_is_in_law))
(assert (not t2_is_spouse_of_taxpayer))
(assert (not t2_same_abode_more_than_half_year))
(assert (not t2_same_abode_entire_year))
(assert (not t2_member_of_household))
(assert (not t2_is_student))
(assert (not t2_is_permanently_totally_disabled))
(assert (not t2_filed_joint_return))
(assert (not t2_joint_return_only_for_refund))
(assert (not t2_is_us_national))
(assert (not t2_is_us_resident))
(assert (not t2_is_resident_of_contiguous_country))
(assert (not t2_is_adopted_child_within_152f1B))
(assert (not t2_is_qualifying_child_of_another_taxpayer))
(assert (not t2_has_own_dependents))
(assert (not t2_taxpayer_is_us_national))

; Expected outcome
(assert (not t2_is_dependent))

(check-sat)
(get-value (
  t2_is_qualifying_child
  t2_is_qualifying_relative
  t2_is_dependent
))

(pop)

(exit)