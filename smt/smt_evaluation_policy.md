# SMT Evaluation Policy

This document freezes the SMT evaluation policy for the Final Term Project. It is designed to stay consistent with the final project writeup preserved in `archive/source_materials/Project_Writup.md` and with the canonical SMT rule base in `smt/cot.smt`.

## 1. Rule Base

Use `smt/cot.smt` as the canonical SMT rule base.

We are not replacing the rule base at this stage. We are freezing the evaluation policy around it.

## 2. Case-Encoding Policy

For each of the six provided fact patterns in the project writeup, encode only the facts that are explicitly stated or directly entailed by the wording.

Do not invent missing numeric facts just to force a `Yes` or `No`.

### 2.1 Minimal-facts rule

If the fact pattern does not specify a fact needed by the SMT model, leave that input unconstrained unless it falls under one of the global conventions below.

This is the core policy choice for the final project.

Reason:

- the writeup allows `Ambiguous` when the SMT result is indeterminate or multiple readings are possible
- several provided fact patterns are intentionally underspecified relative to the full SMT input vocabulary

## 3. Global Conventions

Some values must be fixed globally so that all six cases are evaluated under one consistent setup.

### 3.1 `days_in_year`

Use:

- `days_in_year = 365`

for all six cases.

### 3.2 `exemption_amount`

Use:

- `exemption_amount = 5050.0`

for all six cases.

Reason:

- the final-project writeup does not specify a tax year
- the Project 4 legal analysis already used `5050.0` in the Linda/Marcus scenario, where the gross-income threshold was central
- `5000.0` in Project 4 appeared only in a toy negative test, while `5050.0` was the value used in the more legally discussed scenario

This is a project convention for reproducibility, not a claim about the currently operative real-world tax code.

### 3.3 Unstated financial totals

If a case states only qualitative support facts such as:

- "provides all support"
- "provides more than half of support"
- "covers all other living expenses"

then the final SMT case file may encode the corresponding boolean or inequality-driving numeric relationship, but should not invent unnecessary extra financial detail beyond what is needed to capture that stated relation.

In practice:

- if the text says the taxpayer provides all support, encode support facts consistent with that
- if the text says the taxpayer provides more than half, encode support facts consistent with `> 1/2`
- if the text does not state gross income, leave `gross_income` unconstrained

## 4. Natural-Language-to-SMT Mapping Rules

These rules define how the case text maps into the current SMT variables.

### 4.1 Residence

- "lives with X full-time", "lives with X for the entire year", or equivalent -> encode as full-year same-abode
- "during the school year" with summers elsewhere -> encode as more-than-half-year same-abode, not full-year same-abode
- if residence duration is unclear -> leave the duration input unconstrained

### 4.2 Student status

Map `is_student` conservatively.

- explicit full-time student facts -> `is_student = true`
- explicit failure of the five-calendar-month rule -> `is_student = false`
- wording that does not clearly establish or defeat the five-month rule -> leave `is_student` unconstrained

Example:

- "briefly attended college in January" -> `is_student = false`
- "dropped out after one semester" -> do not force `true` or `false` without further detail

### 4.3 Foster-child treatment

Map a clearly stated foster-family relationship into the child relationship path used by the SMT model.

Operationally:

- for the Sophie fact pattern, treat the foster-child relationship as satisfying the child-side relationship input used by `qc_relationship`

Reason:

- 26 U.S.C. § 152 defines `child` to include an eligible foster child for purposes of this section, and the final-project fact pattern is plainly written as a foster-family dependency scenario

Source:

- [26 U.S.C. § 152](https://www.law.cornell.edu/uscode/text/26/152)

This is an interpretation-layer mapping, not a replacement of the underlying rule base.

### 4.4 Joint return

- if the fact pattern says no joint return -> set `filed_joint_return = false`
- if the fact pattern says a joint return was filed only for refund purposes -> encode the refund-only exception
- if the fact pattern says nothing about joint return -> leave it unconstrained

### 4.5 Citizenship / residency

- if U.S. citizenship or equivalent is stated -> encode it directly
- if a contiguous-country or U.S.-resident fact is stated -> encode it directly
- if none of those facts is stated -> leave those inputs unconstrained

## 5. SMT Verdict Mapping

For each case, run both checks:

1. `assert is_dependent`
2. `assert (not is_dependent)`

Then map the pair of results to an SMT verdict:

- only `is_dependent` satisfiable -> SMT verdict `Yes`
- only `(not is_dependent)` satisfiable -> SMT verdict `No`
- both satisfiable -> SMT verdict `Ambiguous`
- neither satisfiable -> scenario encoding error that must be fixed before reporting results

## 6. Status Mapping for the Final Table

After a model output is normalized to `Yes`, `No`, or `Ambiguous/Unclear`, compare it with the SMT verdict as follows:

- SMT verdict `Ambiguous` -> final status `Ambiguous`
- SMT verdict `Yes` and model verdict `Yes` -> final status `Correct`
- SMT verdict `No` and model verdict `No` -> final status `Correct`
- SMT verdict `Yes` and model verdict `No` -> final status `Error`
- SMT verdict `No` and model verdict `Yes` -> final status `Error`

If the model output is itself unclear, preserve the raw output and handle it during manual review, but do not silently coerce it into a clean `Yes` or `No`.

## 7. Revision Rule

If a model/SMT disagreement appears, the default assumption is not that the SMT base is wrong.

Instead, inspect in this order:

1. whether the natural-language-to-SMT mapping was faithful
2. whether the scenario was genuinely underspecified
3. whether the model made a reasoning error
4. only then whether the SMT rule base itself needs revision

If the SMT rule base is revised, rerun all six cases under the same policy.

## 8. Second-Pass Concretization Policy

The first SMT pass may leave too many facts unconstrained and therefore produce `Ambiguous` for nearly every case. When that happens, a second pass may add limited default assumptions for ordinary domestic tax fact patterns.

These second-pass defaults are allowed only when the prompt does not suggest the contrary.

### 8.1 Default assumptions allowed in the second pass

- if the prompt says nothing about a joint return, set `filed_joint_return = false`
- if the prompt says nothing about disability, set `is_disabled = false`
- if the prompt presents an ordinary domestic family fact pattern and says nothing about foreign citizenship or residency, set `is_us_resident = true`
- if the prompt says nothing about competing claimants and the fact pattern does not naturally raise a tie-breaker issue, set `other_can_claim_qc = false`

### 8.2 Defaults that should remain case-sensitive

Do not force these by blanket default when they are outcome-sensitive:

- `is_student`
- exact support totals when the prompt gives only qualitative support language
- gross income when the prompt gives no number

Instead:

- set them only when the prompt states them directly
- or when the outcome does not depend on them

### 8.3 Goal of the second pass

The goal is not to erase genuine ambiguity. The goal is to remove artificial ambiguity created only by omitted exclusion facts that are ordinarily absent in a plain domestic family scenario.
