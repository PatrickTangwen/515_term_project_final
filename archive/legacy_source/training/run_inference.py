from __future__ import annotations

import argparse
import json
from pathlib import Path

from normalize_output import classify_model_verdict
from prompting import SYSTEM_PROMPT, build_fact_pattern_question


ROOT = Path(__file__).resolve().parents[1]
FACT_PATTERNS_PATH = ROOT / "smt" / "fact_patterns.json"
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


def load_fact_patterns():
    with open(FACT_PATTERNS_PATH) as fh:
        return json.load(fh)


def generate_one(pipe, case):
    user_prompt = build_fact_pattern_question(case["prompt"], case["question"])
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
    outputs = pipe(
        messages,
        **GENERATION_CONFIG,
    )
    generated = outputs[0]["generated_text"][-1]["content"]
    return {
        "id": case["id"],
        "name": case["name"],
        "prompt": case["prompt"],
        "question": case["question"],
        "raw_output": generated,
        "normalized_verdict": classify_model_verdict(generated),
    }


def main():
    args = parse_args()

    fact_patterns = load_fact_patterns()

    if args.dry_run:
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

        output_path = Path(args.output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as fh:
            json.dump(preview, fh, indent=2)
            fh.write("\n")

        print(f"Wrote dry-run inference preview for {len(preview)} cases to {output_path}")
        return

    from transformers import pipeline

    pipe = pipeline(
        "text-generation",
        model=args.model_path,
        tokenizer=args.model_path,
    )

    results = []
    for case in fact_patterns:
        results.append(generate_one(pipe, case))

    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as fh:
        json.dump(results, fh, indent=2)
        fh.write("\n")

    print(f"Wrote {len(results)} inference records to {output_path}")


if __name__ == "__main__":
    main()
