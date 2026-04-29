# First Round #
## 👤 User
I need to translate U.S. legal statutes into Z3 Python code (SMT formalism). Here are some examples of how legal text maps to Z3 constraints, followed by the actual statute I need you to translate.

---

**Example 1: Simple eligibility rule**

Legal text:
"A person is eligible for Program X if the person is at least 18 years old and has an annual income below $30,000."

Z3 translation:
```python
from z3 import *

age = Int('age')
income = Int('income')
is_eligible = Bool('is_eligible')

s = Solver()

# Eligibility: age >= 18 AND income < 30000
s.add(is_eligible == And(age >= 18, income < 30000))
```

---

**Example 2: Rule with two alternative paths and an exclusion**

Legal text:
"A person qualifies for Benefit Y if:
(a) the person is a qualifying worker (defined as someone employed full-time for at least 12 months), OR a qualifying dependent (defined as the spouse or child under 21 of a qualifying worker);
(b) However, no person qualifies if they are currently incarcerated."

Z3 translation:
```python
from z3 import *

is_employed_full_time = Bool('is_employed_full_time')
months_employed = Int('months_employed')
is_spouse_of_worker = Bool('is_spouse_of_worker')
is_child_of_worker = Bool('is_child_of_worker')
age = Int('age')
is_incarcerated = Bool('is_incarcerated')

is_qualifying_worker = Bool('is_qualifying_worker')
is_qualifying_dependent = Bool('is_qualifying_dependent')
qualifies_for_benefit_y = Bool('qualifies_for_benefit_y')

s = Solver()

# (a) Qualifying worker: employed full-time AND >= 12 months
s.add(is_qualifying_worker == And(is_employed_full_time, months_employed >= 12))

# (a) Qualifying dependent: spouse of worker OR (child of worker AND under 21)
s.add(is_qualifying_dependent == Or(
    is_spouse_of_worker,
    And(is_child_of_worker, age < 21)
))

# (a) + (b): qualifies if (worker OR dependent) AND not incarcerated
s.add(qualifies_for_benefit_y == And(
    Or(is_qualifying_worker, is_qualifying_dependent),
    Not(is_incarcerated)
))
```

---

**Example 3: Rule with a relationship list and a numerical threshold**

Legal text:
"For purposes of this section, a 'qualifying family member' means an individual who:
(1) is the taxpayer's parent, grandparent, sibling, or child, and
(2) whose annual medical expenses exceed $5,000, and
(3) for whom the taxpayer pays more than 50% of such expenses."

Z3 translation:
```python
from z3 import *

is_parent = Bool('is_parent')
is_grandparent = Bool('is_grandparent')
is_sibling = Bool('is_sibling')
is_child = Bool('is_child')
medical_expenses = Int('medical_expenses')
taxpayer_payment_ratio = Real('taxpayer_payment_ratio')

is_qualifying_family_member = Bool('is_qualifying_family_member')

s = Solver()

# (1) Relationship test
relationship_test = Or(is_parent, is_grandparent, is_sibling, is_child)

# (2) Medical expenses > $5000
expense_test = medical_expenses > 5000

# (3) Taxpayer pays > 50%
payment_test = taxpayer_payment_ratio > RealVal("0.5")

# All three must hold
s.add(is_qualifying_family_member == And(relationship_test, expense_test, payment_test))
```

---

Now here is the ACTUAL statute I need you to translate:

**26 U.S.C. §152, subsections (a) through (d)**
Full text: https://www.law.cornell.edu/uscode/text/26/152

This statute defines when an individual is a "dependent" of a taxpayer. It has:
- §152(a): Top-level definition (dependent = qualifying child OR qualifying relative)
- §152(b): Three exclusion rules (dependents ineligible to claim dependents, joint return exclusion, citizenship requirement with adopted child exception)
- §152(c): Definition of "qualifying child" (5 conditions: relationship, residency, age with disability exception, self-support, joint return)
- §152(d): Definition of "qualifying relative" (4 conditions: relationship from an expanded list, gross income below exemption amount, taxpayer provides >50% support, not a qualifying child of anyone)

Please translate §152(a)-(d) into a complete, runnable Z3 Python script following the same patterns as my examples above. Specifically:

1. Declare all needed Z3 variables (Bool, Int, Real).
2. Add a comment before each constraint citing the exact subsection (e.g., "# §152(c)(1)(C): age requirements").
3. Define intermediate predicates: is_qualifying_child, is_qualifying_relative.
4. Define the final is_dependent predicate incorporating the §152(b) exceptions.
5. At the end, include two test cases:
   - Test 1 (should be SAT/dependent): A 10-year-old child of the taxpayer, lives with taxpayer all year, taxpayer provides all support, child has no income, U.S. citizen, no joint return.
   - Test 2 (should be SAT/NOT dependent): A 40-year-old unrelated individual, income $80,000, does not live with taxpayer, taxpayer provides no support.

   ## 🤖 ChatGPT 5.3
   Below is a runnable Z3 script that encodes the core §152(a)–(d) structure: dependent = qualifying child or qualifying relative; it applies the joint-return and citizenship/residency rules from §152(b); it models the five core qualifying-child conditions from §152(c)(1) together with the relationship and age subparts in §152(c)(2)–(3); and it models the four core qualifying-relative conditions plus the paragraph (2) relationship list from §152(d)(1)–(2). I model the adopted-child exception in §152(b)(3)(B) with a boolean because that clause cross-references §152(f)(1)(B), which is outside the subsections you asked to formalize. ([Legal Information Institute][1])

```python
from z3 import *

def build_dependent_solver(prefix: str):
    n = lambda name: f"{prefix}_{name}"

    # Core personal facts
    taxpayer_age = Int(n("taxpayer_age"))
    individual_age = Int(n("individual_age"))
    gross_income = Int(n("gross_income"))
    exemption_amount = Int(n("exemption_amount"))

    # Support proportions
    taxpayer_support_ratio = Real(n("taxpayer_support_ratio"))
    individual_self_support_ratio = Real(n("individual_self_support_ratio"))

    # Residency / household
    same_abode_more_than_half_year = Bool(n("same_abode_more_than_half_year"))
    same_abode_entire_year = Bool(n("same_abode_entire_year"))
    member_of_household = Bool(n("member_of_household"))

    # Age/status facts
    is_student = Bool(n("is_student"))
    is_permanently_totally_disabled = Bool(n("is_permanently_totally_disabled"))

    # Joint return facts
    filed_joint_return = Bool(n("filed_joint_return"))
    joint_return_only_for_refund = Bool(n("joint_return_only_for_refund"))

    # Citizenship / residency facts
    is_us_citizen = Bool(n("is_us_citizen"))
    is_us_national = Bool(n("is_us_national"))
    is_us_resident = Bool(n("is_us_resident"))
    is_resident_of_contiguous_country = Bool(n("is_resident_of_contiguous_country"))

    taxpayer_is_us_citizen = Bool(n("taxpayer_is_us_citizen"))
    taxpayer_is_us_national = Bool(n("taxpayer_is_us_national"))

    # Adopted-child exception cross-reference:
    # This stands in for "child of the taxpayer (within the meaning of §152(f)(1)(B))"
    is_adopted_child_within_152f1B = Bool(n("is_adopted_child_within_152f1B"))

    # Relationship facts for §152(c)(2)
    is_child_of_taxpayer = Bool(n("is_child_of_taxpayer"))
    is_descendant_of_child_of_taxpayer = Bool(n("is_descendant_of_child_of_taxpayer"))
    is_sibling_of_taxpayer = Bool(n("is_sibling_of_taxpayer"))
    is_descendant_of_sibling_of_taxpayer = Bool(n("is_descendant_of_sibling_of_taxpayer"))

    # Additional relationship facts for §152(d)(2)
    is_stepbrother_or_stepsister = Bool(n("is_stepbrother_or_stepsister"))
    is_parent_or_ancestor = Bool(n("is_parent_or_ancestor"))
    is_stepfather_or_stepmother = Bool(n("is_stepfather_or_stepmother"))
    is_niece_or_nephew = Bool(n("is_niece_or_nephew"))
    is_aunt_or_uncle = Bool(n("is_aunt_or_uncle"))
    is_in_law = Bool(n("is_in_law"))
    is_spouse_of_taxpayer = Bool(n("is_spouse_of_taxpayer"))

    # Needed for §152(d)(1)(D)
    is_qualifying_child_of_another_taxpayer = Bool(n("is_qualifying_child_of_another_taxpayer"))

    # §152(b)(1): consequence variable
    has_own_dependents = Bool(n("has_own_dependents"))

    # Intermediate predicates
    qc_relationship_test = Bool(n("qc_relationship_test"))
    qc_residency_test = Bool(n("qc_residency_test"))
    qc_age_test = Bool(n("qc_age_test"))
    qc_self_support_test = Bool(n("qc_self_support_test"))
    qc_joint_return_test = Bool(n("qc_joint_return_test"))

    qr_relationship_test = Bool(n("qr_relationship_test"))
    qr_gross_income_test = Bool(n("qr_gross_income_test"))
    qr_support_test = Bool(n("qr_support_test"))
    qr_not_qc_test = Bool(n("qr_not_qc_test"))

    passes_citizenship_test = Bool(n("passes_citizenship_test"))
    base_dependent_under_152a = Bool(n("base_dependent_under_152a"))

    is_qualifying_child = Bool(n("is_qualifying_child"))
    is_qualifying_relative = Bool(n("is_qualifying_relative"))
    is_dependent = Bool(n("is_dependent"))

    s = Solver()

    # Basic non-statutory sanity/domain constraints
    s.add(taxpayer_age >= 0, individual_age >= 0, gross_income >= 0, exemption_amount >= 0)
    s.add(taxpayer_support_ratio >= 0, taxpayer_support_ratio <= 1)
    s.add(individual_self_support_ratio >= 0, individual_self_support_ratio <= 1)
    s.add(Implies(same_abode_entire_year, same_abode_more_than_half_year))

    # §152(c)(2): qualifying-child relationship list
    s.add(qc_relationship_test == Or(
        is_child_of_taxpayer,
        is_descendant_of_child_of_taxpayer,
        is_sibling_of_taxpayer,
        is_descendant_of_sibling_of_taxpayer
    ))

    # §152(c)(1)(B): same principal place of abode for more than half the year
    s.add(qc_residency_test == same_abode_more_than_half_year)

    # §152(c)(3)(A)-(B): age requirements, with disability exception
    s.add(qc_age_test == Or(
        is_permanently_totally_disabled,
        And(
            individual_age < taxpayer_age,
            Or(
                individual_age < 19,
                And(is_student, individual_age < 24)
            )
        )
    ))

    # §152(c)(1)(D): individual did not provide over one-half of own support
    s.add(qc_self_support_test == (individual_self_support_ratio <= RealVal("0.5")))

    # §152(c)(1)(E): no joint return, except a joint return filed only for refund
    s.add(qc_joint_return_test == Or(
        Not(filed_joint_return),
        joint_return_only_for_refund
    ))

    # §152(c)(1): qualifying child = all five conditions
    s.add(is_qualifying_child == And(
        qc_relationship_test,
        qc_residency_test,
        qc_age_test,
        qc_self_support_test,
        qc_joint_return_test
    ))

    # §152(d)(2)(A)-(H): qualifying-relative relationship list
    s.add(qr_relationship_test == Or(
        is_child_of_taxpayer,
        is_descendant_of_child_of_taxpayer,
        is_sibling_of_taxpayer,
        is_stepbrother_or_stepsister,
        is_parent_or_ancestor,
        is_stepfather_or_stepmother,
        is_niece_or_nephew,
        is_aunt_or_uncle,
        is_in_law,
        And(
            same_abode_entire_year,
            member_of_household,
            Not(is_spouse_of_taxpayer)
        )
    ))

    # §152(d)(1)(B): gross income below exemption amount
    s.add(qr_gross_income_test == (gross_income < exemption_amount))

    # §152(d)(1)(C): taxpayer provides over one-half of support
    s.add(qr_support_test == (taxpayer_support_ratio > RealVal("0.5")))

    # §152(d)(1)(D): not a qualifying child of this taxpayer or any other taxpayer
    s.add(qr_not_qc_test == And(
        Not(is_qualifying_child),
        Not(is_qualifying_child_of_another_taxpayer)
    ))

    # §152(d)(1): qualifying relative = all four conditions
    s.add(is_qualifying_relative == And(
        qr_relationship_test,
        qr_gross_income_test,
        qr_support_test,
        qr_not_qc_test
    ))

    # §152(b)(3)(A): citizen/national/resident/contiguous-country rule
    # §152(b)(3)(B): adopted-child exception
    s.add(passes_citizenship_test == Or(
        is_us_citizen,
        is_us_national,
        is_us_resident,
        is_resident_of_contiguous_country,
        And(
            is_adopted_child_within_152f1B,
            same_abode_entire_year,
            member_of_household,
            Or(taxpayer_is_us_citizen, taxpayer_is_us_national)
        )
    ))

    # §152(a): dependent means qualifying child or qualifying relative
    s.add(base_dependent_under_152a == Or(
        is_qualifying_child,
        is_qualifying_relative
    ))

    # §152(b)(2) + §152(a): final dependent must also satisfy joint-return exclusion
    # and citizenship/residency requirement
    s.add(is_dependent == And(
        base_dependent_under_152a,
        Not(filed_joint_return),
        passes_citizenship_test
    ))

    # §152(b)(1): a dependent is treated as having no dependents
    s.add(Implies(is_dependent, Not(has_own_dependents)))

    return s, {
        "taxpayer_age": taxpayer_age,
        "individual_age": individual_age,
        "gross_income": gross_income,
        "exemption_amount": exemption_amount,
        "taxpayer_support_ratio": taxpayer_support_ratio,
        "individual_self_support_ratio": individual_self_support_ratio,
        "same_abode_more_than_half_year": same_abode_more_than_half_year,
        "same_abode_entire_year": same_abode_entire_year,
        "member_of_household": member_of_household,
        "is_student": is_student,
        "is_permanently_totally_disabled": is_permanently_totally_disabled,
        "filed_joint_return": filed_joint_return,
        "joint_return_only_for_refund": joint_return_only_for_refund,
        "is_us_citizen": is_us_citizen,
        "is_us_national": is_us_national,
        "is_us_resident": is_us_resident,
        "is_resident_of_contiguous_country": is_resident_of_contiguous_country,
        "taxpayer_is_us_citizen": taxpayer_is_us_citizen,
        "taxpayer_is_us_national": taxpayer_is_us_national,
        "is_adopted_child_within_152f1B": is_adopted_child_within_152f1B,
        "is_child_of_taxpayer": is_child_of_taxpayer,
        "is_descendant_of_child_of_taxpayer": is_descendant_of_child_of_taxpayer,
        "is_sibling_of_taxpayer": is_sibling_of_taxpayer,
        "is_descendant_of_sibling_of_taxpayer": is_descendant_of_sibling_of_taxpayer,
        "is_stepbrother_or_stepsister": is_stepbrother_or_stepsister,
        "is_parent_or_ancestor": is_parent_or_ancestor,
        "is_stepfather_or_stepmother": is_stepfather_or_stepmother,
        "is_niece_or_nephew": is_niece_or_nephew,
        "is_aunt_or_uncle": is_aunt_or_uncle,
        "is_in_law": is_in_law,
        "is_spouse_of_taxpayer": is_spouse_of_taxpayer,
        "is_qualifying_child_of_another_taxpayer": is_qualifying_child_of_another_taxpayer,
        "has_own_dependents": has_own_dependents,
        "is_qualifying_child": is_qualifying_child,
        "is_qualifying_relative": is_qualifying_relative,
        "is_dependent": is_dependent,
    }


# -------------------------
# Test 1: should be SAT and dependent = True
# 10-year-old child of taxpayer, lives with taxpayer all year, taxpayer provides all support,
# no income, U.S. citizen, no joint return.
# -------------------------
s1, v1 = build_dependent_solver("t1")

# Set all relationship booleans false by default, then override needed ones
for rel in [
    v1["is_descendant_of_child_of_taxpayer"],
    v1["is_sibling_of_taxpayer"],
    v1["is_descendant_of_sibling_of_taxpayer"],
    v1["is_stepbrother_or_stepsister"],
    v1["is_parent_or_ancestor"],
    v1["is_stepfather_or_stepmother"],
    v1["is_niece_or_nephew"],
    v1["is_aunt_or_uncle"],
    v1["is_in_law"],
    v1["is_spouse_of_taxpayer"],
    v1["is_adopted_child_within_152f1B"],
    v1["is_qualifying_child_of_another_taxpayer"],
    v1["is_us_national"],
    v1["is_us_resident"],
    v1["is_resident_of_contiguous_country"],
    v1["taxpayer_is_us_national"],
    v1["is_student"],
    v1["is_permanently_totally_disabled"],
    v1["filed_joint_return"],
    v1["joint_return_only_for_refund"],
    v1["has_own_dependents"],
]:
    s1.add(Not(rel))

s1.add(
    v1["taxpayer_age"] == 35,
    v1["individual_age"] == 10,
    v1["gross_income"] == 0,
    v1["exemption_amount"] == 5000,  # sample test value
    v1["taxpayer_support_ratio"] == RealVal("1.0"),
    v1["individual_self_support_ratio"] == RealVal("0.0"),
    v1["same_abode_more_than_half_year"],
    v1["same_abode_entire_year"],
    v1["member_of_household"],
    v1["is_child_of_taxpayer"],
    v1["is_us_citizen"],
    v1["taxpayer_is_us_citizen"],
    v1["is_dependent"]  # assert that the individual is a dependent
)

result1 = s1.check()
print("Test 1 result:", result1)
if result1 == sat:
    m1 = s1.model()
    print("Test 1 is_dependent =", m1.evaluate(v1["is_dependent"], model_completion=True))
else:
    print("Test 1 unexpectedly UNSAT")

# -------------------------
# Test 2: should be SAT and dependent = False
# 40-year-old unrelated individual, income $80,000, does not live with taxpayer,
# taxpayer provides no support.
# -------------------------
s2, v2 = build_dependent_solver("t2")

for rel in [
    v2["is_child_of_taxpayer"],
    v2["is_descendant_of_child_of_taxpayer"],
    v2["is_sibling_of_taxpayer"],
    v2["is_descendant_of_sibling_of_taxpayer"],
    v2["is_stepbrother_or_stepsister"],
    v2["is_parent_or_ancestor"],
    v2["is_stepfather_or_stepmother"],
    v2["is_niece_or_nephew"],
    v2["is_aunt_or_uncle"],
    v2["is_in_law"],
    v2["is_spouse_of_taxpayer"],
    v2["same_abode_more_than_half_year"],
    v2["same_abode_entire_year"],
    v2["member_of_household"],
    v2["is_student"],
    v2["is_permanently_totally_disabled"],
    v2["filed_joint_return"],
    v2["joint_return_only_for_refund"],
    v2["is_us_national"],
    v2["is_us_resident"],
    v2["is_resident_of_contiguous_country"],
    v2["is_adopted_child_within_152f1B"],
    v2["is_qualifying_child_of_another_taxpayer"],
    v2["has_own_dependents"],
]:
    s2.add(Not(rel))

s2.add(
    v2["taxpayer_age"] == 50,
    v2["individual_age"] == 40,
    v2["gross_income"] == 80000,
    v2["exemption_amount"] == 5000,  # sample test value
    v2["taxpayer_support_ratio"] == RealVal("0.0"),
    v2["individual_self_support_ratio"] == RealVal("1.0"),
    v2["is_us_citizen"],             # citizenship satisfied, but core dependency tests fail
    v2["taxpayer_is_us_citizen"],
    Not(v2["is_dependent"])          # assert that the individual is NOT a dependent
)

result2 = s2.check()
print("Test 2 result:", result2)
if result2 == sat:
    m2 = s2.model()
    print("Test 2 is_dependent =", m2.evaluate(v2["is_dependent"], model_completion=True))
else:
    print("Test 2 unexpectedly UNSAT")
```

Running it should print `sat` / `True` for Test 1 and `sat` / `False` for Test 2.

[1]: https://www.law.cornell.edu/uscode/text/26/152 "26 U.S. Code § 152 - Dependent defined | U.S. Code | US Law | LII / Legal Information Institute"

# First Round #
## 👤 User
now  turn this into an .smt2 version for direct SMT-LIB use.

## 🤖 ChatGPt 5.3
Here is an SMT-LIB 2 version that mirrors the earlier Python model structure and includes both test cases in one file using `push` / `pop`.

```smt2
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
```

Expected output is effectively:

```text
sat
((t1_is_qualifying_child true)
 (t1_is_qualifying_relative false)
 (t1_is_dependent true))

sat
((t2_is_qualifying_child false)
 (t2_is_qualifying_relative false)
 (t2_is_dependent false))
```
