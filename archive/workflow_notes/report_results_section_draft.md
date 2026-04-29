# Final Report Results Section Draft

## Results

I fine-tuned TinyLlama-1.1B with DPO on three preference datasets of size 10, 20, and 50. Each model was then evaluated on the same six fact patterns from the project writeup and compared against the SMT baseline derived from my `cot.smt` specification.

The three models produced the same outcome pattern on all six cases. On the four determinate SMT cases, all three models agreed with SMT: `Alex`, `James`, `Linda`, and `Sophie` were all classified as `Yes`, so each model was correct on 4/4 determinate cases. On the remaining two cases, `Maria` and `Carlos`, the SMT system returned `Ambiguous`, while all three models answered `Yes`.

This means the dataset-size ablation did not show any downstream improvement from 10 to 20 to 50 examples. More data did not change the model's behavior on the final evaluation set. The most stable strength of the fine-tuned models is that they correctly handle straightforward positive dependency cases. The main weakness is that they tend to force a binary answer even when the legal facts are under-specified.

The two SMT-ambiguous cases help explain this limitation. `Maria` is not a qualifying child because she is 25, but the qualifying-relative analysis depends on financial details not provided in the prompt, such as exact gross income and total support. `Carlos` depends on whether “dropping out after one semester” is enough to satisfy the student rule for qualifying-child status. Under my SMT policy, those unresolved facts remain unconstrained, so both cases stay `Ambiguous`. The DPO-trained models did not preserve that ambiguity and instead defaulted to `Yes`.

## Reference Tables

- [small summary table](/Users/tangwenhua/Desktop/515_term_project/515_results/small/summary_table.md)
- [medium summary table](/Users/tangwenhua/Desktop/515_term_project/515_results/medium/summary_table.md)
- [large summary table](/Users/tangwenhua/Desktop/515_term_project/515_results/large/summary_table.md)
