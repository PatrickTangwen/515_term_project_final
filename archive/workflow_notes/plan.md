# Final Term Project Plan

## Scope

This plan follows the requirements in [Project_Writup.md](/Users/tangwenhua/Desktop/515_term_project/Project_Writup.md) and uses the Project 4 materials in [project4](/Users/tangwenhua/Desktop/515_term_project/project4) as the starting context.

The project has three required parts:

1. Create three preference-formatted datasets of sizes 10, 20, and 50.
2. Fine-tune three models on those datasets using DPO.
3. Evaluate the three models on the six provided fact patterns using both model outputs and an SMT verdict.

The final submission must also include the training code/notebook, the SMT specification, the six fact-pattern outputs with SMT verdicts, three summary tables, and a reflection report of at most 500 words.

## Main Decisions

### 1. SMT starting point

Use [project4/PartB/cot.smt](/Users/tangwenhua/Desktop/515_term_project/project4/PartB/cot.smt) as the canonical starting SMT specification.

Reason:

- It is identical to [project4/part1/part1_chatgpt_cot.smt2](/Users/tangwenhua/Desktop/515_term_project/project4/part1/part1_chatgpt_cot.smt2).
- Your Project 4 report explicitly chose the CoT model as the main model because it preserved more legal structure and was reused for later verification.
- It already includes the core predicates needed for final-project evaluation: `is_qualifying_child`, `is_qualifying_relative`, `is_dependent`, the §152(b) exclusions, the qualifying-child tie-breaker, and the qualifying-relative support/income logic.

My current judgment: your final SMT specification should indeed be based on `cot.smt`.

### 2. What should change in the SMT workflow

The likely revision is not a wholesale rewrite of `cot.smt`. The likely revision is the evaluation harness around it.

Reason:

- The six provided final-project fact patterns are partially specified.
- The writeup explicitly allows `Ambiguous` when the SMT result is indeterminate or multiple readings are possible.
- The current Project 4 scenario files mostly use fully concrete assignments, while the final-project fact patterns omit some values such as exact gross income, exact support totals, or exact student-month facts.

So the right final-project SMT workflow is:

1. Keep `cot.smt` as the rule base.
2. Build one scenario file per provided fact pattern that asserts only the facts actually given.
3. Run two checks for each case:
   - can `is_dependent` be satisfied?
   - can `(not is_dependent)` be satisfied?
4. Map results as follows:
   - only `is_dependent` satisfiable -> SMT verdict `Yes`
   - only `(not is_dependent)` satisfiable -> SMT verdict `No`
   - both satisfiable -> SMT verdict `Ambiguous`
   - neither satisfiable -> inconsistent scenario encoding, fix the scenario file

This is the cleanest way to match the writeup's `Ambiguous` category without inventing unstated facts.

### 3. DPO is the correct Part 2 route for this project

You chose DPO instead of LoRA. That choice is consistent with the writeup because:

- Part 1 explicitly requires preference-formatted data with `prompt`, `chosen`, and `rejected`.
- DPO uses that format directly.
- The legal task is not only about producing an answer, but about preferring legally correct reasoning over plausible but wrong reasoning.

The main tradeoff is that DPO introduces more training complexity than a simple supervised run, so HPC smoke testing becomes important early.

## High-Level Execution Order

The safest order is:

1. Freeze the SMT baseline and the final evaluation policy.
2. Build the 10-example dataset first.
3. Expand 10 -> 20 -> 50 as strict supersets for a clean ablation.
4. Prepare the DPO training code locally.
5. Run an HPC smoke test before full training.
6. Train the three dataset-size variants on HPC.
7. Run model inference on the six provided fact patterns.
8. Run the SMT evaluation harness on the same six patterns.
9. Adjudicate disagreements and revise the SMT specification only if the legal logic is actually wrong.
10. Generate the three summary tables and the final report.

## Responsibility Split

| Stage | What happens | Owner | HPC required |
|---|---|---|---|
| Part 1 dataset drafting | Create `small`, `medium`, `large` DPO JSON files | Codex can do this | No |
| Dataset review | Quick legal sanity review of examples and edge cases | You + Codex | No |
| SMT baseline selection | Confirm `cot.smt` as base and define ambiguity policy | Codex can do this | No |
| SMT scenario encoding | Convert the six provided fact patterns into SMT case files | Codex can do this | No |
| DPO training script | Prepare training/inference/evaluation code | Codex can do this | No |
| Environment verification | Check whether the needed Python packages exist on HPC | You on HPC, guided by Codex | Yes |
| Package installation request if needed | Ask HPC for missing libraries early | You | Yes |
| Model training | Run three DPO jobs and save outputs/checkpoints/logs | You on HPC | Yes |
| Model inference on six cases | Run the trained checkpoints on the six provided fact patterns | You on HPC, guided by Codex | Yes |
| Result collation | Compare model outputs with SMT verdicts and build tables | Codex can do this once outputs are available | No |
| Final report writing | Draft the <=500-word reflection and run instructions | Codex can do this | No |

## Part-by-Part Plan

## Part 1: Create Your Dataset

### Goal

Produce three DPO datasets in the exact required format:

```json
{
  "prompt": "...",
  "chosen": "...",
  "rejected": "..."
}
```

The three dataset sizes must be:

- `small`: 10 examples
- `medium`: 20 examples
- `large`: 50 examples

### Dataset design principle

Do not make the 20 and 50 example sets independent random collections. Make them strict supersets:

- `medium` = `small` + 10 new examples
- `large` = `medium` + 30 new examples

This keeps the ablation interpretable. The main changing variable is dataset size, not a totally different sample distribution.

### Example construction strategy

Build the dataset around legal coverage, not paraphrase volume.

The first 10 examples should cover the core doctrinal skeleton:

1. clear qualifying child
2. clear non-qualifying child because of age
3. clear non-qualifying child because of residence
4. clear non-qualifying child because of self-support
5. clear qualifying relative
6. clear non-qualifying relative because of gross income
7. clear non-qualifying relative because taxpayer support is insufficient
8. joint-return exclusion
9. citizenship/residency issue
10. a tie-breaker or borderline threshold case

The next 10 examples should add threshold-sensitive and confusion-prone cases:

- exactly half vs more than half support
- under 19 vs 19
- student under 24 vs not a student
- parents vs non-parent claimant situations
- same-abode full year vs more than half-year vs not enough

The last 30 examples should add diversity in wording and legal failure modes:

- different family roles
- mixed support/income facts
- incomplete reasoning in rejected answers
- common LLM mistakes like the Marcus error from Project 4
- fact patterns that require checking both qualifying-child and qualifying-relative paths

### How to build `chosen` and `rejected`

`chosen` should be:

- legally correct under the rule set you are training against
- short but reasoned
- explicit about why the answer is yes or no
- consistent with 26 U.S.C. §152 as modeled in the project

`rejected` should not be random nonsense. It should be a plausible legal mistake such as:

- confusing taxpayer support with self-support
- ignoring the income threshold for qualifying relatives
- treating a non-student 20-year-old as still passing the age rule
- skipping the residence requirement
- stopping after one pathway without checking the other

This is the main advantage of DPO here: you can train the model against realistic legal-reasoning errors.

### Exclusions

- Do not include the six provided evaluation fact patterns in any training dataset.
- Do not include near-clones of the six provided evaluation fact patterns.

### What I can do

I can draft all three datasets and a format-validation script locally.

### What you need to do

You should review the final 10/20/50 examples once before training, mainly to confirm that the distribution of edge cases is what you want.

### External LLM involvement

Not required.

If later you want more candidate `rejected` answers quickly, I can give you prompts for another LLM, but this is optional rather than necessary.

## Part 2: Fine-Tune the Model with DPO

### Goal

Train three TinyLlama-1.1B checkpoints or model outputs, one for each dataset size, using DPO.

### Training setup

Preferred base model:

- `TinyLlama/TinyLlama-1.1B-Chat-v1.0` or another comparably small open-source model only if HPC compatibility forces a change

Preferred trainer family:

- `trl` with `DPOTrainer`

Likely runtime dependencies:

- `transformers`
- `datasets`
- `trl`
- `accelerate`
- `torch`

Do not install anything yet inside this planning session. When we get to implementation, if a package is missing in `pytorch_env`, I will stop and ask you before installing it, as required by your repo instructions.

### Important risk to check early

DPO is the correct objective for your choice, but it is more operationally fragile than plain supervised fine-tuning. So before full training, do an HPC smoke test with:

1. one tiny dataset file
2. one very short training run
3. one short inference test

Only after that should you launch the real three-run ablation.

### What I can do

I can prepare:

- the DPO training script
- the data loader
- the inference script
- a results aggregation script
- a reproducible run command template
- an HPC batch script once we know the scheduler details

### What you must do

You must handle the actual HPC steps:

1. upload code and data to HPC
2. run the smoke test
3. request missing packages early if HPC does not already have them
4. launch the three final training jobs
5. keep the logs and output directories

### What must stay fixed across the ablation

To keep the Part 3 comparison meaningful, fix these across all three runs:

- base model
- prompt template
- training script
- random seed
- optimizer and scheduler settings
- inference settings used later in evaluation

The only intended primary difference should be dataset size.

## Part 3: Evaluate on the Six Provided Fact Patterns

### Goal

For each of the three trained models and each of the six required cases:

1. run the model
2. run the SMT evaluation
3. compare the two
4. label `Correct`, `Error`, or `Ambiguous`

That yields 18 model-case comparisons total.

### Model-side evaluation

Use one fixed inference prompt template for all six fact patterns and for all three checkpoints.

The model output should be recorded in a normalized way, ideally including:

- raw response text
- extracted final verdict: `Yes`, `No`, or `Ambiguous/Unclear`
- optional short reasoning snippet for manual review

### SMT-side evaluation

This is the part where `cot.smt` needs an evaluation wrapper rather than just Project 4 style concrete scenario files.

For each provided fact pattern:

1. translate only the stated facts into SMT assertions
2. leave unstated facts unconstrained unless we intentionally choose a global background assumption
3. run satisfiability with `is_dependent`
4. run satisfiability with `(not is_dependent)`
5. convert the pair of answers into `Yes`, `No`, or `Ambiguous`

### One issue to resolve before implementation

The final-project fact patterns do not specify every legal parameter.

The biggest recurring example is the qualifying-relative gross-income threshold:

- `cot.smt` uses `exemption_amount` as an explicit input
- the final-project fact patterns do not specify a tax year

So we should decide one of these two approaches before implementation:

1. keep `exemption_amount` as a fixed global assumption for the whole project, probably matching your Project 4 convention
2. leave it unconstrained and allow more `Ambiguous` SMT outcomes

My recommendation:

- keep case-specific missing facts unconstrained
- but choose a single global `exemption_amount` convention for the whole evaluation, document it, and use it consistently

That gives cleaner and more reproducible SMT verdicts than letting the threshold float freely.

### Another probable revision point

The provided fact patterns include a foster-family case.

Your current `cot.smt` does not explicitly name a foster-child relationship input. So one of the following will likely be needed:

1. a documented mapping from foster-child facts into the existing child relationship input, or
2. a small revision to the SMT relation layer to represent that cross-reference cleanly

This is a targeted revision. It is not a reason to abandon `cot.smt` as the base model.

### Error analysis workflow

Whenever the model and SMT disagree:

1. manually read the fact pattern
2. inspect the model output
3. inspect which SMT predicates drove the result
4. decide whether the issue is:
   - model error
   - SMT specification bug
   - genuine ambiguity in the fact pattern
5. if the SMT logic is wrong, revise the SMT spec and rerun all six cases for consistency

This follows the writeup directly.

### What I can do

I can create:

- the six SMT case files
- the SMT evaluation script
- the result-comparison script
- the final summary tables after you bring back the model outputs

### What you must do

You must run the three trained models on HPC and return the outputs or logs.

## Report and Final Deliverables

### Required report content

The report must stay under 500 words and answer exactly these three questions:

1. dataset ablation: what changed from 10 -> 20 -> 50?
2. method justification: why DPO instead of LoRA, and what are the tradeoffs?
3. model behavior: strengths, weaknesses, and error patterns

### Also required at the beginning of the report

If the code needs special runtime instructions for grading on HPC, put them at the very beginning of the report:

- required packages
- hardware assumptions
- memory assumptions
- launch instructions if needed

### Separate summary-table artifact

The writeup also requires the fact-pattern summary tables in a separate PDF or text file. So plan for:

- one concise tables file containing all three model-size tables
- the report as a separate artifact

### What I can do

I can draft:

- the final reflection report
- the tables file
- the run instructions block
- the dataset-construction documentation for `chosen` and `rejected`

## Recommended File Layout

This is not mandated by the writeup, but it will keep the project organized:

```text
final_project/
  data/
    dpo_small.json
    dpo_medium.json
    dpo_large.json
  smt/
    cot_base.smt2
    fact_patterns.json
    cases/
    run_smt_eval.py
  training/
    train_dpo.py
    run_inference.py
    aggregate_results.py
  outputs/
    small/
    medium/
    large/
  report/
    summary_tables.md
    reflection.md
```

## Concrete Sequence With Handoffs

### Phase 1: planning and spec freeze

1. Confirm `cot.smt` as the legal base.
2. Decide the global `exemption_amount` convention for final evaluation.
3. Decide whether foster-child treatment will be handled by mapping or by a small SMT relation update.

Owner:

- Codex drafts
- you confirm the two project-level assumptions if needed

### Phase 2: dataset creation

1. Draft the 10-example dataset.
2. Review and refine the 10 examples.
3. Expand to 20 as a superset.
4. Expand to 50 as a superset.
5. Validate JSON formatting and remove accidental overlap with the six evaluation cases.

Owner:

- Codex can do the drafting and validation
- you do a final sanity pass

### Phase 3: local code preparation

1. Create DPO training script.
2. Create inference script.
3. Create SMT evaluation harness.
4. Create result-comparison script.
5. Create run instructions.

Owner:

- Codex

### Phase 4: HPC smoke test

1. Upload the project to HPC.
2. Verify package availability.
3. Run one very short DPO test.
4. Run one very short inference test.

Owner:

- you run on HPC
- Codex helps interpret failures

### Phase 5: full training and evaluation

1. Run small/medium/large DPO training jobs.
2. Run inference on the six required fact patterns for each trained model.
3. Bring back logs and outputs.
4. Run SMT evaluation locally.
5. Compare outputs and label each row.

Owner:

- you run HPC jobs
- Codex handles the local collation and analysis

### Phase 6: final writeup

1. Build the three summary tables.
2. Draft the <=500-word reflection.
3. Add HPC run instructions at the top if needed.
4. Prepare the final submission file list.

Owner:

- Codex drafts
- you do final submission packaging

## Immediate Next Step

The best next step is not HPC yet.

The next step should be:

1. freeze the SMT evaluation policy
2. draft the 10-example DPO dataset first

That will give us the cleanest foundation for everything else.
