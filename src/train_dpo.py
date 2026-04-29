import argparse
import json
from pathlib import Path

from .prompting import SYSTEM_PROMPT, build_dpo_training_prompt


DEFAULT_MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
DEFAULT_SEED = 42
TRAINING_CONFIG = {
    "max_length": 512,
    "truncation_mode": "keep_start",
    "per_device_train_batch_size": 1,
    "gradient_accumulation_steps": 8,
    "learning_rate": 5e-6,
    "num_train_epochs": 3.0,
    "logging_steps": 10,
    "save_steps": 50,
}


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def load_examples(path):
    with open(path) as fh:
        return json.load(fh)


def format_examples(examples):
    formatted = []
    for example in examples:
        formatted.append(
            {
                "prompt": build_dpo_training_prompt(example),
                "chosen": example["chosen"],
                "rejected": example["rejected"],
            }
        )
    return formatted


def ensure_output_dir(path):
    output_dir = Path(path)
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def write_training_manifest(dataset_path, output_dir, examples):
    output_dir = ensure_output_dir(output_dir)
    manifest_path = output_dir / "training_manifest.json"
    payload = {
        "model_name": DEFAULT_MODEL_NAME,
        "dataset": str(dataset_path),
        "num_examples": len(examples),
        "seed": DEFAULT_SEED,
        "system_prompt": SYSTEM_PROMPT,
        **TRAINING_CONFIG,
    }
    with open(manifest_path, "w") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return manifest_path


def train_model(dataset_path, output_dir, dry_run=False):
    examples = load_examples(dataset_path)
    formatted = format_examples(examples)
    manifest_path = write_training_manifest(dataset_path, output_dir, formatted)

    if dry_run:
        print(f"Loaded {len(formatted)} formatted DPO examples from {dataset_path}")
        print(f"Wrote training manifest to {manifest_path}")
        return manifest_path

    from datasets import Dataset
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import DPOConfig, DPOTrainer

    train_dataset = Dataset.from_list(formatted)
    tokenizer = AutoTokenizer.from_pretrained(DEFAULT_MODEL_NAME)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"

    model = AutoModelForCausalLM.from_pretrained(DEFAULT_MODEL_NAME)

    training_args = DPOConfig(
        output_dir=str(output_dir),
        max_length=TRAINING_CONFIG["max_length"],
        truncation_mode=TRAINING_CONFIG["truncation_mode"],
        per_device_train_batch_size=TRAINING_CONFIG["per_device_train_batch_size"],
        gradient_accumulation_steps=TRAINING_CONFIG["gradient_accumulation_steps"],
        learning_rate=TRAINING_CONFIG["learning_rate"],
        num_train_epochs=TRAINING_CONFIG["num_train_epochs"],
        logging_steps=TRAINING_CONFIG["logging_steps"],
        save_steps=TRAINING_CONFIG["save_steps"],
        seed=DEFAULT_SEED,
        remove_unused_columns=False,
        report_to=[],
    )

    trainer = DPOTrainer(
        model=model,
        args=training_args,
        processing_class=tokenizer,
        train_dataset=train_dataset,
    )

    trainer.train()
    trainer.save_model(output_dir)
    tokenizer.save_pretrained(output_dir)
    return manifest_path


def main():
    args = parse_args()
    train_model(args.dataset, args.output_dir, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
