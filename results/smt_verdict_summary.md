# SMT Verdict Summary

This file records the current SMT-only verdicts produced from `smt/cot.smt` and the six rendered case files.

| Case | Name | SMT Verdict |
|---|---|---|
| case_1 | Alex | Yes |
| case_2 | Maria | Ambiguous |
| case_3 | James | Yes |
| case_4 | Linda | Yes |
| case_5 | Carlos | Ambiguous |
| case_6 | Sophie | Yes |

## Ambiguity policy

`Ambiguous` means both `is_dependent` and `(not is_dependent)` remain satisfiable because outcome-sensitive facts are intentionally unconstrained.
