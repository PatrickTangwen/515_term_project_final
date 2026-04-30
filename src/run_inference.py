import argparse
import json
from pathlib import Path

from .normalize_output import classify_model_verdict
from .paths import SMT_DIR
from .prompting import SYSTEM_PROMPT, build_fact_pattern_question


FACT_PATTERNS_PATH = SMT_DIR / "fact_patterns.json"
GENERATION_CONFIG = {
    "max_new_tokens": 160,
    "temperature": 0.0,
    "do_sample": False,
}


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--output-path", required=True)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def load_fact_patterns(path=FACT_PATTERNS_PATH):
    with open(path) as fh:
        return json.load(fh)


def generate_one(pipe, case):
    user_prompt = build_fact_pattern_question(case["prompt"], case["question"])
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
    outputs = pipe(messages, **GENERATION_CONFIG)
    generated = outputs[0]["generated_text"][-1]["content"]
    return {
        "id": case["id"],
        "name": case["name"],
        "prompt": case["prompt"],
        "question": case["question"],
        "raw_output": generated,
        "normalized_verdict": classify_model_verdict(generated),
    }


def write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def write_dry_run_preview(output_path, fact_patterns):
    preview = []
    for case in fact_patterns:
        preview.append(
            {
                "id": case["id"],
                "name": case["name"],
                "prompt_preview": build_fact_pattern_question(
                    case["prompt"], case["question"]
                )[:200],
            }
        )
    write_json(output_path, preview)
    print(f"Wrote dry-run inference preview for {len(preview)} cases to {output_path}")


def load_text_generation_pipeline(model_path):
    from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

    model_dir = str(Path(model_path))
    tokenizer = AutoTokenizer.from_pretrained(model_dir)
    model = AutoModelForCausalLM.from_pretrained(model_dir)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    return pipeline(
        "text-generation",
        model=model,
        tokenizer=tokenizer,
    )


def run_inference_on_fact_patterns(model_path, output_path, dry_run=False):
    fact_patterns = load_fact_patterns()

    if dry_run:
        write_dry_run_preview(output_path, fact_patterns)
        return output_path

    pipe = load_text_generation_pipeline(model_path)

    results = []
    for case in fact_patterns:
        results.append(generate_one(pipe, case))

    write_json(output_path, results)
    print(f"Wrote {len(results)} inference records to {output_path}")
    return output_path


def main():
    args = parse_args()
    run_inference_on_fact_patterns(
        args.model_path,
        args.output_path,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
