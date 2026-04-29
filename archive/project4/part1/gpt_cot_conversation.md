# First Round #
## 👤 User
I am working on a project that translates U.S. tax law into SMT (Satisfiability Modulo Theories) formalism using Z3 in Python. 

Here is the legal text I need to formalize: 26 U.S.C. §152, subsections (a) through (d). This statute defines when an individual qualifies as a "dependent" of a taxpayer. The full text is available at: https://www.law.cornell.edu/uscode/text/26/152

Before writing any code, please analyze the logical structure of §152(a)-(d) step by step:

1. Identify the top-level definition of "dependent" in §152(a).
2. List all the exception/exclusion rules in §152(b).
3. Break down the definition of "qualifying child" in §152(c) into individual conditions, and explain what each condition checks.
4. Break down the definition of "qualifying relative" in §152(d) into individual conditions, and explain what each condition checks.
5. For each condition, identify what variables/inputs would be needed (e.g., age, income, relationship type, residency status, etc.).

Please present this as a structured logical breakdown, using clear labels like:
- is_dependent ⟺ is_qualifying_child ∨ is_qualifying_relative
- is_qualifying_child ⟺ condition_c1 ∧ condition_c2 ∧ ... 

Think step by step. Do NOT write any code yet.

## 🤖 ChatGPT 5.3
Below is a **statute-first logical breakdown** of **26 U.S.C. §152(a)–(d)**. I’ll use:

* `T` = taxpayer
* `I` = individual being tested
* `Y` = taxpayer’s taxable year
* `CY(Y)` = the calendar year in which `Y` begins

I am separating:

1. the **core definition** in §152(a),
2. the **global exception rules** in §152(b),
3. the **qualifying child** test in §152(c),
4. the **qualifying relative** test in §152(d),
5. the **inputs/variables** each condition needs. ([U.S. Code][1])

## 1) Top-level definition in §152(a)

The statute’s top-level definition is:

`candidate_dependent(T, I, Y) ⟺ is_qualifying_child(T, I, Y) ∨ is_qualifying_relative(T, I, Y)` ([U.S. Code][1])

More precisely for formalization, §152(a) gives the **base definition**, and §152(b) then adds **global exclusions / special rules**. So a practical statute-level shape is:

`is_dependent(T, I, Y) ⟺ candidate_dependent(T, I, Y) ∧ passes_b2(T, I, Y) ∧ passes_b3(T, I, Y)`

with §152(b)(1) treated as a **separate consequence rule**, not as a condition on whether `I` is T’s dependent. ([U.S. Code][1])

## 2) Exception / exclusion rules in §152(b)

### b1. Dependents ineligible

If `I` is a dependent of some taxpayer for a taxable year beginning in calendar year `CY`, then `I` is treated as having **no dependents** for any taxable year of `I` that begins in the same calendar year. This does **not** negate `I` being someone else’s dependent; it prevents `I` from having dependents of their own in that calendar year. ([U.S. Code][1])

Logical form:

`is_dependent(T, I, Y) → no_dependents_of_own(I, CY(Y))` ([U.S. Code][1])

Needed inputs:

* whether `I` is a dependent of another taxpayer,
* `I`’s own taxable year(s),
* the relevant calendar year alignment. ([U.S. Code][1])

### b2. Married dependents

An individual is **not** treated as a dependent if the individual filed a **joint return** with their spouse under §6013 for the taxable year beginning in the same calendar year as the taxpayer’s taxable year. ([U.S. Code][1])

Logical form:

`passes_b2(T, I, Y) ⟺ ¬ filed_joint_return_with_spouse(I, CY(Y))` ([U.S. Code][1])

Needed inputs:

* marital status / spouse identity,
* whether `I` filed a joint return under §6013,
* the tax year of that joint return,
* matching calendar year. ([U.S. Code][1])

### b3. Citizens or nationals of other countries

By default, an individual is **excluded** from “dependent” status if they are **not** a U.S. citizen or national, **unless** they are a **resident of the United States** or of a **country contiguous to the United States**. There is also a special adopted-child exception. ([U.S. Code][1])

Base rule:

`passes_b3_general(T, I, Y) ⟺ us_citizen_or_national(I) ∨ resident_of_us(I, Y) ∨ resident_of_contiguous_country(I, Y)` ([U.S. Code][1])

#### b3 adopted-child exception

Even if the general citizenship/residency rule fails, the exclusion does **not** apply to a taxpayer’s adopted child if:

1. the child has the same principal place of abode as the taxpayer,
2. the child is a member of the taxpayer’s household for the taxpayer’s taxable year, and
3. the taxpayer is a U.S. citizen or national. ([U.S. Code][1])

Logical form:

`passes_b3(T, I, Y) ⟺ passes_b3_general(T, I, Y) ∨ adopted_child_exception(T, I, Y)` ([U.S. Code][1])

Needed inputs:

* citizenship / nationality,
* U.S. residency status,
* contiguous-country residency status,
* whether `I` is the taxpayer’s adopted child within §152(f)(1)(B),
* principal place of abode,
* household membership,
* taxpayer citizenship/nationality. ([U.S. Code][1])

## 3) Breakdown of “qualifying child” in §152(c)

The core definition is:

`candidate_qualifying_child(T, I, Y) ⟺ c1_relationship ∧ c2_abode ∧ c3_age ∧ c4_self_support ∧ c5_joint_return` ([U.S. Code][1])

Then §152(c)(4) adds a **tie-breaker** if more than one taxpayer could claim the same individual. So for implementation, it is often cleaner to distinguish:

`is_qualifying_child_candidate(T, I, Y)` from `is_qualifying_child(T, I, Y)` where the latter also respects the tie-breaker winner. ([U.S. Code][1])

### c1. Relationship test

`c1_relationship(T, I, Y)` checks whether `I` bears one of the allowed relationships:

* child of the taxpayer, or descendant of such child,
* brother, sister, stepbrother, or stepsister of the taxpayer, or descendant of any such relative. ([U.S. Code][1])

Logical form:

`c1_relationship ⟺ child_or_descendant(T, I) ∨ sibling_line_or_descendant(T, I)` ([U.S. Code][1])

What it checks:

* whether `I` falls into one of the statutorily allowed family categories for qualifying-child status. ([U.S. Code][1])

Needed inputs:

* relationship type,
* lineage / descendant facts,
* step-relationship facts,
* adoption / foster-child facts from §152(f)(1),
* half-sibling facts from §152(f)(4). ([U.S. Code][1])

### c2. Same principal place of abode test

`c2_abode(T, I, Y)` checks whether `I` had the **same principal place of abode** as `T` for **more than one-half** of the taxpayer’s taxable year. ([U.S. Code][1])

Logical form:

`c2_abode ⟺ shared_principal_abode_for_more_than_half_year(T, I, Y)` ([U.S. Code][1])

What it checks:

* residence/cohabitation duration with the taxpayer. ([U.S. Code][1])

Needed inputs:

* principal abode of `T`,
* principal abode of `I`,
* count or fraction of days/months/nights during `Y`,
* threshold “more than one-half of Y.” ([U.S. Code][1])

### c3. Age test

`c3_age(T, I, Y)` checks whether `I` is:

1. **younger than the taxpayer**, and
2. either

   * under 19 at the close of `CY(Y)`, or
   * a student under 24 at the close of `CY(Y)`,
   * or permanently and totally disabled, in which case the age requirements are treated as met. ([U.S. Code][1])

Logical form:

`c3_age ⟺ younger_than_taxpayer(I, T, CY(Y)) ∧ (under_19(I, CY(Y)) ∨ (student(I, CY(Y)) ∧ under_24(I, CY(Y))) ∨ permanently_totally_disabled(I, CY(Y)))` ([U.S. Code][1])

What it checks:

* comparative age relative to the taxpayer,
* age threshold,
* student status,
* disability override. ([U.S. Code][1])

Needed inputs:

* date of birth / age at end of `CY(Y)`,
* taxpayer age,
* student status under §152(f)(2),
* disability status under §22(e)(3). ([U.S. Code][1])

### c4. Self-support test

`c4_self_support(T, I, Y)` checks whether `I` **did not provide over one-half of their own support** for the calendar year in which the taxpayer’s taxable year begins. ([U.S. Code][1])

Logical form:

`c4_self_support ⟺ own_support_contributed_by_I(I, CY(Y)) ≤ 1/2 total_support(I, CY(Y))` ([U.S. Code][1])

What it checks:

* the child’s own contribution to their support, not the taxpayer’s contribution. ([U.S. Code][1])

Needed inputs:

* total support amount for `I`,
* support contributed by `I`,
* support accounting period = `CY(Y)`. ([U.S. Code][1])

### c5. Joint return test

`c5_joint_return(T, I, Y)` checks whether `I` **has not filed a joint return** with their spouse for the taxable year beginning in `CY(Y)`, **other than only for a claim of refund**. ([U.S. Code][1])

Logical form:

`c5_joint_return ⟺ ¬ joint_return_filed(I, CY(Y)) ∨ refund_only_joint_return(I, CY(Y))` ([U.S. Code][1])

What it checks:

* whether the individual’s joint return bars qualifying-child status,
* with a refund-only carveout in §152(c)(1)(E). ([U.S. Code][1])

Needed inputs:

* whether `I` filed a joint return,
* spouse identity,
* whether the filing was solely to claim a refund,
* return year alignment. ([U.S. Code][1])

### c6. Tie-breaker / conflict rule in §152(c)(4)

This is **not part of the five-element core definition**, but it matters if more than one taxpayer could claim the same child. The statute resolves the conflict as follows:

* parent beats non-parent,
* if two parents both claim and do not file jointly: parent with longer residence period wins,
* if equal residence time: parent with higher AGI wins,
* if no parent claims: a non-parent may claim only if that taxpayer’s AGI exceeds the highest AGI of any parent. ([U.S. Code][1])

Logical form sketch:

`is_qualifying_child(T, I, Y) ⟺ is_qualifying_child_candidate(T, I, Y) ∧ wins_tiebreaker_under_c4(T, I, Y)` ([U.S. Code][1])

Needed inputs:

* set of all candidate claimants,
* whether each candidate is a parent,
* child’s residence duration with each parent,
* each candidate’s AGI,
* whether parents filed jointly,
* whether any parent actually claims the child. ([U.S. Code][1])

## 4) Breakdown of “qualifying relative” in §152(d)

The core definition is:

`is_qualifying_relative(T, I, Y) ⟺ d1_relationship ∧ d2_gross_income ∧ d3_support ∧ d4_not_qc_of_anyone` ([U.S. Code][1])

### d1. Relationship test

`d1_relationship(T, I, Y)` checks whether `I` is one of the listed relatives, or alternatively is a qualifying household member. The listed categories are:

* child or descendant of a child,
* brother, sister, stepbrother, or stepsister,
* father, mother, or ancestor of either,
* stepfather or stepmother,
* niece or nephew,
* aunt or uncle,
* in-law categories,
* or a non-spouse who has the same principal place of abode as the taxpayer and is a member of the taxpayer’s household for the taxable year. ([U.S. Code][1])

Logical form:

`d1_relationship ⟺ listed_relative(T, I) ∨ household_member_nonspouse(T, I, Y)` ([U.S. Code][1])

What it checks:

* whether `I` is in the enumerated relationship list,
* or qualifies through continuous household membership. ([U.S. Code][1])

Needed inputs:

* relationship type,
* lineage / descendant facts,
* in-law status,
* whether `I` was the taxpayer’s spouse at any time during `Y`,
* same principal place of abode,
* household membership during `Y`,
* whether the household relationship violates local law, because §152(f)(3) says such a person is not treated as a household member. ([U.S. Code][1])

### d2. Gross income test

`d2_gross_income(T, I, Y)` checks whether `I`’s gross income for `CY(Y)` is **less than the exemption amount** defined in §151(d). ([U.S. Code][1])

Logical form:

`d2_gross_income ⟺ gross_income(I, CY(Y)) < exemption_amount(CY(Y))` ([U.S. Code][1])

What it checks:

* whether the individual’s income is below the statutory threshold for that year. ([U.S. Code][1])

Needed inputs:

* `I`’s gross income,
* the relevant year,
* the §151(d) exemption amount for that year. ([U.S. Code][1])

#### d2 modifier: disabled sheltered-workshop income exclusion

For a permanently and totally disabled individual, certain income from a sheltered workshop is excluded from gross income for this test if the medical-care conditions in §152(d)(4) are satisfied. This modifies how `gross_income(I, CY(Y))` is computed. ([U.S. Code][1])

Needed inputs:

* disability status,
* income source,
* whether the workshop qualifies,
* whether medical care is the principal reason for presence,
* whether the income is incident solely to that medical care. ([U.S. Code][1])

### d3. Support test

`d3_support(T, I, Y)` checks whether the taxpayer provided **over one-half** of `I`’s support for `CY(Y)`. ([U.S. Code][1])

Logical form:

`d3_support ⟺ support_provided_by_taxpayer(T, I, CY(Y)) > 1/2 total_support(I, CY(Y))` ([U.S. Code][1])

What it checks:

* whether the taxpayer, rather than the individual, bore most of the support burden. ([U.S. Code][1])

Needed inputs:

* total support for `I`,
* support provided by `T`,
* support contributions from others,
* accounting period = `CY(Y)`. ([U.S. Code][1])

#### d3 modifier: multiple support agreement

If no one person provided over half the support, the taxpayer can still be treated as satisfying the support test if:

1. no one person contributed over half,
2. more than half came from a group of persons each of whom would otherwise qualify,
3. the taxpayer contributed more than 10%,
4. every other >10% contributor in that group files a written declaration not to claim the individual. ([U.S. Code][1])

Logical form:

`d3_support ⟺ direct_support_over_half(T, I, CY(Y)) ∨ deemed_support_under_multiple_support_agreement(T, I, CY(Y))` ([U.S. Code][1])

Needed inputs:

* support contributions by each contributor,
* set of contributors,
* whether each contributor otherwise would qualify,
* which contributors exceeded 10%,
* written declarations from the others. ([U.S. Code][1])

#### d3 modifier: support special rules

For support calculations:

* alimony / separate maintenance paid to a spouse is **not** treated as support paid by the payor spouse for any dependent,
* if a parent remarries, support received from the new spouse is treated as support received from the parent. ([U.S. Code][1])

Needed inputs:

* payment type,
* divorce/separation instrument,
* whether the payment satisfies the statutory alimony definition,
* remarriage status,
* support received from new spouse. ([U.S. Code][1])

### d4. Not a qualifying child of any taxpayer

`d4_not_qc_of_anyone(T, I, Y)` checks that `I` is **not** a qualifying child of:

* this taxpayer, or
* any other taxpayer,
  for any taxable year beginning in `CY(Y)`. ([U.S. Code][1])

Logical form:

`d4_not_qc_of_anyone ⟺ ¬∃U . is_qualifying_child(U, I, taxable_year_beginning_in(CY(Y)))` ([U.S. Code][1])

What it checks:

* qualifying-relative status is a fallback category; if the person is a qualifying child of anyone, they fail this test. ([U.S. Code][1])

Needed inputs:

* universe of possible taxpayers `U`,
* qualifying-child predicates for those taxpayers,
* same-calendar-year alignment. ([U.S. Code][1])

## 5) Input / variable inventory by condition

Here is the compact variable inventory you would likely need for an SMT model.

### Core identity / relationship variables

* `relationship_type(T, I)`
* `is_descendant_of(X, Y)`
* `is_step_relation(T, I)`
* `is_half_sibling(T, I)`
* `is_adopted_child_of(T, I)`
* `is_eligible_foster_child_of(T, I)`
* `is_spouse_of(T, I, Y)` ([U.S. Code][1])

### Residence / household variables

* `principal_abode(T, period)`
* `principal_abode(I, period)`
* `shared_abode_duration(T, I, Y)`
* `is_member_of_household(T, I, Y)`
* `household_relationship_violates_local_law(T, I, Y)` ([U.S. Code][1])

### Age / student / disability variables

* `birth_date(I)`
* `age_at_end_of_calendar_year(I, CY)`
* `age_at_end_of_calendar_year(T, CY)`
* `is_student(I, CY)`
* `is_permanently_totally_disabled(I, CY)` ([U.S. Code][1])

### Return-filing / marital variables

* `filed_joint_return(I, CY)`
* `joint_return_spouse(I, CY)`
* `refund_only_joint_return(I, CY)`
* `marital_status(I, CY)` ([U.S. Code][1])

### Citizenship / residency variables

* `is_us_citizen(I)`
* `is_us_national(I)`
* `is_us_resident(I, Y)`
* `is_resident_of_contiguous_country(I, Y)`
* `is_us_citizen_or_national(T)` ([U.S. Code][1])

### Support / income variables

* `gross_income(I, CY)`
* `exemption_amount(CY)`
* `total_support(I, CY)`
* `support_from_taxpayer(T, I, CY)`
* `support_from_individual(I, CY)`
* `support_from_contributor(C, I, CY)`
* `is_alimony_or_separate_maintenance(payment)`
* `support_from_new_spouse_of_parent(...)`
* `sheltered_workshop_income(I, CY)` ([U.S. Code][1])

### Tie-breaker variables

* `candidate_claimants(I, CY)`
* `is_parent_of(U, I)`
* `residence_duration_with_parent(U, I, Y)`
* `agi(U, Y)`
* `parent_claimed_child(U, I, Y)`
* `parents_file_joint_return_together(...)` ([U.S. Code][1])

## One modeling note to flag before coding

There is a **textual tension** between:

* **§152(b)(2)**, which literally says a joint return bars dependent status, and
* **§152(c)(1)(E)**, which expressly allows a refund-only joint return for qualifying-child status.

Treasury’s 2017 proposed regulations discuss this and point to legislative history saying the joint-return restriction does not apply where the return was filed solely to obtain a refund and neither spouse would have separate-return liability. For a **strict statute-first SMT model**, you may want to keep these as separate predicates and decide explicitly later whether to encode the interpretive refund-only exception globally or only inside the qualifying-child branch. ([Federal Register][2])

If you want, the next step can be turning this breakdown into a clean **predicate vocabulary and dependency graph** for Z3, still without writing solver code yet.

[1]: https://uscode.house.gov/view.xhtml?req=%28title%3A26+section%3A152+edition%3Aprelim%29 "26 USC 152: Dependent defined"
[2]: https://www.federalregister.gov/documents/2017/01/19/2017-01056/definition-of-dependent "
      Federal Register
       \:: 
      Definition of Dependent
    "



# Second Round #
## 👤 User
Great. Now based on your logical analysis above, please translate §152(a)-(d) into a Z3 Python script.

Requirements:
1. Use z3-solver Python API (from z3 import *).
2. Declare all necessary variables as Z3 Bool, Int, or Real sorts.
3. Encode each legal condition as a Z3 constraint.
4. Define the final predicate `is_dependent` that combines qualifying_child, qualifying_relative, and the §152(b) exceptions.
5. Include comments in the code mapping each constraint back to the specific subsection (e.g., "# §152(c)(1)(B): same principal place of abode for more than half the year").
6. At the end, add a simple test: assert a scenario where a 16-year-old child lives with the taxpayer full-time, taxpayer provides all support, the child has no income, is a U.S. citizen, and has not filed a joint return. Check that the solver returns sat and that is_dependent is True.
7. Also add a second test where a 30-year-old non-relative with high income should NOT be a dependent.

Please write the complete, runnable Python script.

## 🤖 ChatGPT 5.3
Here is a complete Z3 Python script that encodes **§152(a)–(d)**, with `is_dependent` built from the qualifying-child and qualifying-relative branches plus the §152(b) exclusions. It includes the §152(c)(4) tie-breaker in a one-competitor form, treats §152(b)(1) as a consequence rule rather than an element of dependency status, and adds the two tests you asked for. ([U.S. Code][1])

I could not execute it here because `z3-solver` is not installed in this runtime, but the script is syntactically valid Python.

```python
from z3 import *

def build_case(prefix: str):
    v = {}

    # -------- Primitive input variables --------
    bool_inputs = [
        # Relationship / household facts
        "rel_child_or_descendant",
        "rel_sibling_or_descendant",
        "rel_parent_or_ancestor",
        "rel_step_parent",
        "rel_niece_nephew",
        "rel_aunt_uncle",
        "rel_in_law",
        "spouse_of_taxpayer_during_year",
        "household_member_entire_year",
        "relationship_violates_local_law",
        "same_abode_entire_year",

        # Personal status
        "is_student",
        "is_disabled",

        # Return filing
        "filed_joint_return",
        "refund_only_joint_return",

        # Citizenship / residency
        "is_us_citizen_or_national_individual",
        "is_us_resident",
        "is_resident_of_contiguous_country",
        "is_adopted_child",
        "is_us_citizen_or_national_taxpayer",

        # Qualifying-child tie-breaker inputs
        "other_can_claim_qc",
        "taxpayer_is_parent",
        "other_claimant_is_parent",
        "parents_file_joint_return_together",
        "no_parent_claims_child",
        "is_qc_of_other_taxpayer",

        # Qualifying-relative special rules
        "sheltered_workshop_income_excludable",
        "multiple_support_no_one_over_half",
        "multiple_support_group_over_half",
        "multiple_support_taxpayer_over_10pct",
        "multiple_support_others_over_10pct_signed",
    ]

    int_inputs = [
        "age_individual",
        "age_taxpayer",
        "days_in_year",
        "days_same_abode",
        "days_with_other_claimant",
    ]

    real_inputs = [
        "gross_income",
        "exemption_amount",
        "total_support",
        "support_from_taxpayer",
        "support_from_taxpayer_as_alimony",
        "support_from_taxpayer_new_spouse_to_child",
        "support_from_individual",
        "sheltered_workshop_income",
        "agi_taxpayer",
        "agi_other_claimant",
        "highest_parent_agi",
    ]

    for name in bool_inputs:
        v[name] = Bool(f"{prefix}_{name}")
    for name in int_inputs:
        v[name] = Int(f"{prefix}_{name}")
    for name in real_inputs:
        v[name] = Real(f"{prefix}_{name}")

    # -------- Derived legal predicates --------
    v["passes_b2_textual_strict"] = Bool(f"{prefix}_passes_b2_textual_strict")
    v["passes_b2"] = Bool(f"{prefix}_passes_b2")
    v["passes_b3_general"] = Bool(f"{prefix}_passes_b3_general")
    v["adopted_child_exception"] = Bool(f"{prefix}_adopted_child_exception")
    v["passes_b3"] = Bool(f"{prefix}_passes_b3")

    v["qc_relationship"] = Bool(f"{prefix}_qc_relationship")
    v["qc_same_abode"] = Bool(f"{prefix}_qc_same_abode")
    v["qc_age"] = Bool(f"{prefix}_qc_age")
    v["qc_self_support"] = Bool(f"{prefix}_qc_self_support")
    v["qc_joint_return"] = Bool(f"{prefix}_qc_joint_return")
    v["wins_qc_tiebreaker"] = Bool(f"{prefix}_wins_qc_tiebreaker")
    v["is_qualifying_child_candidate"] = Bool(f"{prefix}_is_qualifying_child_candidate")
    v["is_qualifying_child"] = Bool(f"{prefix}_is_qualifying_child")

    v["qr_relationship"] = Bool(f"{prefix}_qr_relationship")
    v["qr_gross_income"] = Bool(f"{prefix}_qr_gross_income")
    v["qr_support_direct"] = Bool(f"{prefix}_qr_support_direct")
    v["qr_support_multiple"] = Bool(f"{prefix}_qr_support_multiple")
    v["qr_support"] = Bool(f"{prefix}_qr_support")
    v["qr_not_qc_of_anyone"] = Bool(f"{prefix}_qr_not_qc_of_anyone")
    v["is_qualifying_relative"] = Bool(f"{prefix}_is_qualifying_relative")

    v["dependent_has_no_dependents_of_own"] = Bool(f"{prefix}_dependent_has_no_dependents_of_own")
    v["is_dependent"] = Bool(f"{prefix}_is_dependent")

    v["effective_gross_income"] = Real(f"{prefix}_effective_gross_income")
    v["effective_support_from_taxpayer"] = Real(f"{prefix}_effective_support_from_taxpayer")

    constraints = []

    # -------- Domain constraints --------
    constraints += [
        v["age_individual"] >= 0,
        v["age_taxpayer"] >= 0,
        v["days_in_year"] > 0,
        v["days_same_abode"] >= 0,
        v["days_same_abode"] <= v["days_in_year"],
        v["days_with_other_claimant"] >= 0,
        v["days_with_other_claimant"] <= v["days_in_year"],

        v["gross_income"] >= 0,
        v["exemption_amount"] >= 0,
        v["total_support"] >= 0,
        v["support_from_taxpayer"] >= 0,
        v["support_from_taxpayer_as_alimony"] >= 0,
        v["support_from_taxpayer_new_spouse_to_child"] >= 0,
        v["support_from_individual"] >= 0,
        v["sheltered_workshop_income"] >= 0,
        v["agi_taxpayer"] >= 0,
        v["agi_other_claimant"] >= 0,
        v["highest_parent_agi"] >= 0,
    ]

    # ============================================================
    # §152(b): Exceptions
    # ============================================================

    # §152(b)(2): strict textual rule: a joint return blocks dependent status
    constraints.append(
        v["passes_b2_textual_strict"] == Not(v["filed_joint_return"])
    )

    # Harmonized rule used for final predicate:
    # treat a refund-only joint return as not disqualifying,
    # consistent with §152(c)(1)(E).
    constraints.append(
        v["passes_b2"] == Or(Not(v["filed_joint_return"]), v["refund_only_joint_return"])
    )

    # §152(b)(3)(A): citizen/national or U.S./contiguous-country resident
    constraints.append(
        v["passes_b3_general"] ==
        Or(
            v["is_us_citizen_or_national_individual"],
            v["is_us_resident"],
            v["is_resident_of_contiguous_country"],
        )
    )

    # §152(b)(3)(B): exception for adopted child
    constraints.append(
        v["adopted_child_exception"] ==
        And(
            v["is_adopted_child"],
            v["same_abode_entire_year"],
            v["household_member_entire_year"],
            v["is_us_citizen_or_national_taxpayer"],
        )
    )

    constraints.append(
        v["passes_b3"] == Or(v["passes_b3_general"], v["adopted_child_exception"])
    )

    # ============================================================
    # §152(c): Qualifying child
    # ============================================================

    # §152(c)(1)(A), §152(c)(2): relationship
    constraints.append(
        v["qc_relationship"] ==
        Or(v["rel_child_or_descendant"], v["rel_sibling_or_descendant"])
    )

    # §152(c)(1)(B): same principal place of abode for more than half the year
    constraints.append(
        v["qc_same_abode"] == (2 * v["days_same_abode"] > v["days_in_year"])
    )

    # §152(c)(1)(C), §152(c)(3): age requirements
    # Disabled individuals satisfy the age requirement directly.
    constraints.append(
        v["qc_age"] ==
        Or(
            v["is_disabled"],
            And(
                v["age_individual"] < v["age_taxpayer"],
                Or(
                    v["age_individual"] < 19,
                    And(v["is_student"], v["age_individual"] < 24),
                )
            )
        )
    )

    # §152(c)(1)(D): individual did not provide over one-half of own support
    constraints.append(
        v["qc_self_support"] == (2 * v["support_from_individual"] <= v["total_support"])
    )

    # §152(c)(1)(E): no joint return, except refund-only joint return
    constraints.append(
        v["qc_joint_return"] ==
        Or(Not(v["filed_joint_return"]), v["refund_only_joint_return"])
    )

    constraints.append(
        v["is_qualifying_child_candidate"] ==
        And(
            v["qc_relationship"],
            v["qc_same_abode"],
            v["qc_age"],
            v["qc_self_support"],
            v["qc_joint_return"],
        )
    )

    # §152(c)(4): special rule when two or more taxpayers can claim the same child
    # Encoded here as one taxpayer versus one possible competing claimant.
    constraints.append(
        v["wins_qc_tiebreaker"] ==
        If(
            Not(v["other_can_claim_qc"]),
            True,
            Or(
                # §152(c)(4)(A)(i): parent beats non-parent
                And(v["taxpayer_is_parent"], Not(v["other_claimant_is_parent"])),

                # If both parents file jointly together, treat the parent-taxpayer side as able to claim.
                And(v["taxpayer_is_parent"], v["other_claimant_is_parent"], v["parents_file_joint_return_together"]),

                # §152(c)(4)(B): both are parents, not filing jointly:
                # longer residence wins; tie goes to higher AGI
                And(
                    v["taxpayer_is_parent"],
                    v["other_claimant_is_parent"],
                    Not(v["parents_file_joint_return_together"]),
                    Or(
                        v["days_same_abode"] > v["days_with_other_claimant"],
                        And(
                            v["days_same_abode"] == v["days_with_other_claimant"],
                            v["agi_taxpayer"] > v["agi_other_claimant"],
                        )
                    )
                ),

                # §152(c)(4)(A)(ii): if no parent priority applies, higher AGI wins
                And(
                    Not(v["taxpayer_is_parent"]),
                    Not(v["other_claimant_is_parent"]),
                    v["agi_taxpayer"] > v["agi_other_claimant"],
                ),

                # §152(c)(4)(C): if a parent could claim but no parent does,
                # a non-parent may claim only if taxpayer AGI exceeds highest parent AGI
                And(
                    Not(v["taxpayer_is_parent"]),
                    v["other_claimant_is_parent"],
                    v["no_parent_claims_child"],
                    v["agi_taxpayer"] > v["highest_parent_agi"],
                ),
            )
        )
    )

    constraints.append(
        v["is_qualifying_child"] ==
        And(v["is_qualifying_child_candidate"], v["wins_qc_tiebreaker"])
    )

    # ============================================================
    # §152(d): Qualifying relative
    # ============================================================

    # §152(d)(2): relationship categories
    constraints.append(
        v["qr_relationship"] ==
        Or(
            v["rel_child_or_descendant"],
            v["rel_sibling_or_descendant"],
            v["rel_parent_or_ancestor"],
            v["rel_step_parent"],
            v["rel_niece_nephew"],
            v["rel_aunt_uncle"],
            v["rel_in_law"],

            # §152(d)(2)(H): same abode + household member, but not spouse
            And(
                Not(v["spouse_of_taxpayer_during_year"]),
                v["same_abode_entire_year"],
                v["household_member_entire_year"],
                Not(v["relationship_violates_local_law"]),
            ),
        )
    )

    # §152(d)(4): sheltered-workshop income exclusion
    constraints.append(
        v["effective_gross_income"] ==
        v["gross_income"] -
        If(v["sheltered_workshop_income_excludable"], v["sheltered_workshop_income"], RealVal("0"))
    )

    # §152(d)(1)(B): gross income less than exemption amount
    constraints.append(
        v["qr_gross_income"] == (v["effective_gross_income"] < v["exemption_amount"])
    )

    # §152(d)(5)(A): special rules for support
    # - subtract alimony/separate maintenance payments from taxpayer support
    # - add support from taxpayer's new spouse, treated as from the parent-taxpayer
    constraints.append(
        v["effective_support_from_taxpayer"] ==
        v["support_from_taxpayer"] - v["support_from_taxpayer_as_alimony"] + v["support_from_taxpayer_new_spouse_to_child"]
    )

    # §152(d)(1)(C): taxpayer provides over one-half of support
    constraints.append(
        v["qr_support_direct"] == (2 * v["effective_support_from_taxpayer"] > v["total_support"])
    )

    # §152(d)(3): multiple support agreement
    constraints.append(
        v["qr_support_multiple"] ==
        And(
            v["multiple_support_no_one_over_half"],
            v["multiple_support_group_over_half"],
            v["multiple_support_taxpayer_over_10pct"],
            v["multiple_support_others_over_10pct_signed"],
        )
    )

    constraints.append(
        v["qr_support"] == Or(v["qr_support_direct"], v["qr_support_multiple"])
    )

    # §152(d)(1)(D): not a qualifying child of taxpayer or any other taxpayer
    constraints.append(
        v["qr_not_qc_of_anyone"] ==
        And(Not(v["is_qualifying_child"]), Not(v["is_qc_of_other_taxpayer"]))
    )

    constraints.append(
        v["is_qualifying_relative"] ==
        And(
            v["qr_relationship"],
            v["qr_gross_income"],
            v["qr_support"],
            v["qr_not_qc_of_anyone"],
        )
    )

    # ============================================================
    # §152(a): Final dependent predicate
    # ============================================================

    constraints.append(
        v["is_dependent"] ==
        And(
            Or(v["is_qualifying_child"], v["is_qualifying_relative"]),
            v["passes_b2"],
            v["passes_b3"],
        )
    )

    # §152(b)(1): consequence rule only; not part of the definition of is_dependent
    constraints.append(
        Implies(v["is_dependent"], v["dependent_has_no_dependents_of_own"])
    )

    return v, constraints, bool_inputs, int_inputs, real_inputs


def assign_inputs(solver, v, bool_inputs, int_inputs, real_inputs, assignment):
    """
    Assign every primitive input variable.
    - Unspecified booleans default to False
    - Unspecified numeric inputs default to 0
    - days_in_year defaults to 365
    """
    for name in bool_inputs:
        solver.add(v[name] == BoolVal(bool(assignment.get(name, False))))

    for name in int_inputs:
        default = 365 if name == "days_in_year" else 0
        solver.add(v[name] == assignment.get(name, default))

    for name in real_inputs:
        value = assignment.get(name, "0")
        solver.add(v[name] == RealVal(str(value)))


if __name__ == "__main__":
    # ------------------------------------------------------------
    # Test 1:
    # 16-year-old child lives with taxpayer full-time,
    # taxpayer provides all support, child has no income,
    # U.S. citizen, no joint return -> should be dependent.
    # ------------------------------------------------------------
    v1, c1, b1, i1, r1 = build_case("case1")
    s1 = Solver()
    s1.add(c1)

    assign_inputs(s1, v1, b1, i1, r1, {
        # Core child facts
        "rel_child_or_descendant": True,
        "taxpayer_is_parent": True,
        "is_us_citizen_or_national_individual": True,
        "dependent_has_no_dependents_of_own": True,

        # Residence / age
        "same_abode_entire_year": True,
        "household_member_entire_year": True,
        "age_individual": 16,
        "age_taxpayer": 40,
        "days_in_year": 365,
        "days_same_abode": 365,

        # Income / support
        "gross_income": "0",
        "exemption_amount": "5000",
        "total_support": "10000",
        "support_from_taxpayer": "10000",
        "support_from_individual": "0",

        # AGI / tie-breaker
        "agi_taxpayer": "80000",
        "agi_other_claimant": "0",
        "highest_parent_agi": "0",
    })

    # Require dependent status in this scenario
    s1.add(v1["is_dependent"])

    result1 = s1.check()
    print("Test 1 check:", result1)
    if result1 == sat:
        m1 = s1.model()
        print("Test 1 is_dependent =", m1.evaluate(v1["is_dependent"], model_completion=True))
        print("Test 1 is_qualifying_child =", m1.evaluate(v1["is_qualifying_child"], model_completion=True))
        print("Test 1 is_qualifying_relative =", m1.evaluate(v1["is_qualifying_relative"], model_completion=True))
    else:
        print("Test 1 failed unexpectedly.")

    # ------------------------------------------------------------
    # Test 2:
    # 30-year-old non-relative with high income should NOT be dependent.
    # ------------------------------------------------------------
    v2, c2, b2, i2, r2 = build_case("case2")
    s2 = Solver()
    s2.add(c2)

    assign_inputs(s2, v2, b2, i2, r2, {
        "is_us_citizen_or_national_individual": True,
        "dependent_has_no_dependents_of_own": False,

        "age_individual": 30,
        "age_taxpayer": 40,
        "days_in_year": 365,
        "days_same_abode": 0,

        "gross_income": "100000",
        "exemption_amount": "5000",
        "total_support": "10000",
        "support_from_taxpayer": "0",
        "support_from_individual": "10000",

        "agi_taxpayer": "80000",
        "agi_other_claimant": "0",
        "highest_parent_agi": "0",
    })

    result2 = s2.check()
    print("Test 2 base facts check:", result2)
    if result2 == sat:
        m2 = s2.model()
        print("Test 2 is_dependent =", m2.evaluate(v2["is_dependent"], model_completion=True))
        print("Test 2 is_qualifying_child =", m2.evaluate(v2["is_qualifying_child"], model_completion=True))
        print("Test 2 is_qualifying_relative =", m2.evaluate(v2["is_qualifying_relative"], model_completion=True))
    else:
        print("Test 2 base facts were inconsistent.")

    # Stronger negative test: forcing is_dependent should make the solver return UNSAT.
    s2_force = Solver()
    s2_force.add(c2)
    assign_inputs(s2_force, v2, b2, i2, r2, {
        "is_us_citizen_or_national_individual": True,
        "dependent_has_no_dependents_of_own": True,

        "age_individual": 30,
        "age_taxpayer": 40,
        "days_in_year": 365,
        "days_same_abode": 0,

        "gross_income": "100000",
        "exemption_amount": "5000",
        "total_support": "10000",
        "support_from_taxpayer": "0",
        "support_from_individual": "10000",

        "agi_taxpayer": "80000",
        "agi_other_claimant": "0",
        "highest_parent_agi": "0",
    })
    s2_force.add(v2["is_dependent"])
    print("Test 2 with forced is_dependent check:", s2_force.check())
```

[1]: https://uscode.house.gov/view.xhtml?edition=prelim&num=0&req=granuleid%3AUSC-prelim-title26-section152 "26 USC 152: Dependent defined"

# Third Round #
## 👤 User
Please create an .smt2 version so that i can run Z3 on SMTLIB on the web
## 🤖 ChatGPT 5.3
Done — here is the SMT-LIB file:

[Download the .smt2 file](sandbox:/mnt/data/uscode_26_152_a_to_d.smt2)

It includes:

* the full `is_dependent` encoding for §152(a)–(d),
* comments mapping constraints to subsections,
* Test 1 expecting `sat` with `is_dependent = true`,
* Test 2 expecting `sat` with `is_dependent = false`,
* Test 2B forcing dependency and expecting `unsat`.

When you run it in the Z3 web interface, the expected pattern is:

* Test 1: `sat`
* Test 2: `sat`
* Test 2B: `unsat`

One important note: this file follows the same modeling choice as the earlier Python version and uses the **harmonized** `§152(b)(2)` / `§152(c)(1)(E)` treatment, so a refund-only joint return does not disqualify the individual.
