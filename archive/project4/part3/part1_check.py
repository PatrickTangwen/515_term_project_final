from __future__ import annotations

from pathlib import Path
from typing import Iterable

from z3 import Solver, sat


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
COT_PATH = PROJECT_ROOT / "part1" / "part1_chatgpt_cot.smt2"
FEWSHOT_PATH = PROJECT_ROOT / "part1" / "part1_chatgpt_few_shot.smt2"


def sanitize_smt(text: str) -> str:
    drop_prefixes = (
        "(check-sat)",
        "(get-value",
        "(echo ",
        "(push",
        "(pop",
    )

    kept_lines: list[str] = []
    skip_balance = 0
    for line in text.splitlines():
        stripped = line.strip()
        if skip_balance > 0:
            skip_balance += stripped.count("(") - stripped.count(")")
            continue
        if stripped.startswith(drop_prefixes):
            if stripped.startswith("(get-value"):
                skip_balance = stripped.count("(") - stripped.count(")")
            continue
        kept_lines.append(line)
    return "\n".join(kept_lines).strip() + "\n"


def extract_between(text: str, start_marker: str, end_marker: str | None = None) -> str:
    if start_marker not in text:
        raise ValueError(f"Could not find {start_marker!r}")
    tail = text.split(start_marker, 1)[1]
    if end_marker is not None:
        if end_marker not in tail:
            raise ValueError(f"Could not find {end_marker!r} after {start_marker!r}")
        tail = tail.split(end_marker, 1)[0]
    return tail


def print_truths(solver: Solver, names: Iterable[str]) -> None:
    for name in names:
        solver.push()
        solver.from_string(f"(assert {name})")
        is_true = solver.check() == sat
        solver.pop()
        print(f"{name} = {str(is_true).lower()}")


def run_case(title: str, smt_text: str, names: Iterable[str]) -> None:
    solver = Solver()
    solver.from_string(sanitize_smt(smt_text))

    result = solver.check()
    print(title)
    print(f"check = {result}")
    if result == sat:
        print_truths(solver, names)
    print()


def run_cot_checks() -> None:
    model_text = COT_PATH.read_text()
    prefix_marker = "; TEST 1"
    test2_marker = "; TEST 2"
    test2b_marker = "; TEST 2B"

    if prefix_marker not in model_text:
        raise ValueError(f"Could not find {prefix_marker!r} in {COT_PATH.name}")
    prefix = model_text.split(prefix_marker, 1)[0].rstrip() + "\n"

    test1 = extract_between(model_text, prefix_marker, test2_marker)
    test2 = extract_between(model_text, test2_marker, test2b_marker)
    test2b = extract_between(model_text, test2b_marker, None)

    names = [
        "is_dependent",
        "is_qualifying_child",
        "is_qualifying_relative",
        "passes_b2",
        "passes_b3",
    ]

    run_case("=== CoT / Test 1 ===", prefix + test1, names)
    run_case("=== CoT / Test 2 ===", prefix + test2, names)
    run_case("=== CoT / Test 2B ===", prefix + test2b, names)


def run_fewshot_checks() -> None:
    model_text = FEWSHOT_PATH.read_text()
    push_marker = "(push)"
    pop_marker = "(pop)"
    blocks = model_text.split(push_marker)
    if len(blocks) < 3:
        raise ValueError(f"Expected two push blocks in {FEWSHOT_PATH.name}")

    test1_body = blocks[1].split(pop_marker, 1)[0]
    test2_body = blocks[2].split(pop_marker, 1)[0]
    test1 = push_marker + test1_body + pop_marker
    test2 = push_marker + test2_body + pop_marker

    run_case(
        "=== Few-shot / Test 1 ===",
        test1,
        [
            "t1_is_dependent",
            "t1_is_qualifying_child",
            "t1_is_qualifying_relative",
            "t1_passes_citizenship_test",
        ],
    )
    run_case(
        "=== Few-shot / Test 2 ===",
        test2,
        [
            "t2_is_dependent",
            "t2_is_qualifying_child",
            "t2_is_qualifying_relative",
            "t2_passes_citizenship_test",
        ],
    )


def main() -> None:
    print("Part 1 checks")
    print()
    run_cot_checks()
    run_fewshot_checks()


if __name__ == "__main__":
    main()
