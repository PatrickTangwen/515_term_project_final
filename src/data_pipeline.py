import json
import re

from .paths import DATASETS


EXPECTED_SIZES = {
    "small": 10,
    "medium": 20,
    "large": 50,
}

REQUIRED_KEYS = {"prompt", "chosen", "rejected"}

EVALUATION_CASES = [
    {
        "name": "Alex",
        "text": "Alex is 17 years old, lives with his aunt full-time, and his aunt pays all of his living expenses. His parents live in a different state and provide no financial support.",
    },
    {
        "name": "Maria",
        "text": "Maria is a 25-year-old graduate student who lives in university housing. Her parents pay her tuition but she covers all other living expenses through a graduate stipend.",
    },
    {
        "name": "James",
        "text": "James is 15 years old and lives with his parents during the school year, but spends summers with his grandparents. His parents claim him on their taxes and provide all of his financial support.",
    },
    {
        "name": "Linda",
        "text": "Linda is 45 years old, lives with her adult daughter, and earned $5,000 this year from part-time work. Her daughter provides more than half of Linda's total support for the year.",
    },
    {
        "name": "Carlos",
        "text": "Carlos is a 19-year-old who dropped out of college after one semester. He lives with his parents, works part-time earning $8,000 per year, but his parents still provide the majority of his financial support.",
    },
    {
        "name": "Sophie",
        "text": "Sophie is 16 years old, lives with a foster family, and has no contact with her biological parents. The foster family provides all of her financial support.",
    },
]


def normalize_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())


def tokens(text):
    return normalize_text(text).split()


def load_dataset(path):
    with open(path) as fh:
        return json.load(fh)


def validate_item(item, dataset_name, index):
    problems = []
    item_keys = set(item.keys())
    if item_keys != REQUIRED_KEYS:
        problems.append(
            f"{dataset_name}[{index}] keys {sorted(item_keys)} do not match {sorted(REQUIRED_KEYS)}"
        )

    for key in REQUIRED_KEYS:
        value = item.get(key)
        if not isinstance(value, str):
            problems.append(f"{dataset_name}[{index}] field {key!r} is not a string")
            continue
        if not value.strip():
            problems.append(f"{dataset_name}[{index}] field {key!r} is empty")

    return problems


def jaccard_score(left_text, right_text):
    left = set(tokens(left_text))
    right = set(tokens(right_text))
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def substring_overlap(left_text, right_text):
    left = normalize_text(left_text)
    right = normalize_text(right_text)
    return left in right or right in left


def collect_overlap_flags(dataset_name, items):
    flags = []
    for index, item in enumerate(items, start=1):
        prompt = item["prompt"]
        prompt_tokens = set(tokens(prompt))

        for case in EVALUATION_CASES:
            case_name = case["name"]
            case_text = case["text"]
            case_tokens = set(tokens(case_text))

            if case_name.lower() in prompt.lower():
                flags.append(
                    f"{dataset_name}[{index}] mentions evaluation-case name {case_name!r}"
                )
                continue

            if substring_overlap(prompt, case_text):
                flags.append(
                    f"{dataset_name}[{index}] has direct text overlap with evaluation case {case_name}"
                )
                continue

            shared = prompt_tokens & case_tokens
            score = jaccard_score(prompt, case_text)
            if len(shared) >= 8 and score >= 0.35:
                flags.append(
                    f"{dataset_name}[{index}] may be near evaluation case {case_name} "
                    f"(shared_tokens={len(shared)}, jaccard={score:.2f})"
                )
    return flags


def validate_datasets(dataset_paths=None):
    paths = dataset_paths or DATASETS
    datasets = {}
    for name, path in paths.items():
        datasets[name] = load_dataset(path)

    problems = []
    for name, expected_size in EXPECTED_SIZES.items():
        items = datasets[name]
        if not isinstance(items, list):
            problems.append(f"{name} dataset is not a JSON list")
            continue

        if len(items) != expected_size:
            problems.append(
                f"{name} dataset has {len(items)} items; expected {expected_size}"
            )

        for index, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                problems.append(f"{name}[{index}] is not a JSON object")
                continue
            problems.extend(validate_item(item, name, index))

    if datasets["medium"][: len(datasets["small"])] != datasets["small"]:
        problems.append("medium is not a strict prefix extension of small")

    if datasets["large"][: len(datasets["medium"])] != datasets["medium"]:
        problems.append("large is not a strict prefix extension of medium")

    overlap_flags = []
    for name, items in datasets.items():
        overlap_flags.extend(collect_overlap_flags(name, items))

    return {
        "sizes": {name: len(items) for name, items in datasets.items()},
        "problems": problems,
        "overlap_flags": overlap_flags,
    }


def print_validation_report(report):
    print("Dataset validation")
    print()
    for name in ["small", "medium", "large"]:
        print(f"{name}: {report['sizes'][name]} items")
    print()

    if report["problems"]:
        print("Problems:")
        for problem in report["problems"]:
            print(f"- {problem}")
    else:
        print("Problems: none")

    print()
    if report["overlap_flags"]:
        print("Overlap flags:")
        for flag in report["overlap_flags"]:
            print(f"- {flag}")
    else:
        print("Overlap flags: none")


def main():
    print_validation_report(validate_datasets())


if __name__ == "__main__":
    main()
