from __future__ import annotations

from pathlib import Path
from typing import Iterable

from z3 import Solver, sat


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
SCENARIOS = [
    PROJECT_ROOT / "part2" / "scenario1_dependent.smt2",
    PROJECT_ROOT / "part2" / "scenario2_not_dependent.smt2",
    PROJECT_ROOT / "part2" / "scenario3_borderline.smt2",
]


def sanitize_smt(text: str) -> str:
    drop_prefixes = (
        "(check-sat)",
        "(get-value",
        "(echo ",
        "(push",
        "(pop",
        "(assert is_dependent)",
        "(assert (not is_dependent))",
    )

    kept_lines: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(drop_prefixes):
            continue
        kept_lines.append(line)
    return "\n".join(kept_lines).strip() + "\n"


def print_truths(solver: Solver, names: Iterable[str]) -> None:
    for name in names:
        solver.push()
        solver.from_string(f"(assert {name})")
        is_true = solver.check() == sat
        solver.pop()
        print(f"{name} = {str(is_true).lower()}")


def run_scenario(path: Path) -> None:
    solver = Solver()
    solver.from_string(sanitize_smt(path.read_text()))

    result = solver.check()
    print(f"=== {path.name} ===")
    print(f"check = {result}")
    if result != sat:
        print()
        return

    names = [
        "is_dependent",
        "is_qualifying_child",
        "is_qualifying_relative",
        "passes_b2",
        "passes_b3",
        "qc_age",
        "qc_same_abode",
        "qc_self_support",
        "qr_gross_income",
        "qr_support",
    ]
    print_truths(solver, names)
    print()


def main() -> None:
    print("Part 2 checks")
    print()
    for scenario_path in SCENARIOS:
        run_scenario(scenario_path)


if __name__ == "__main__":
    main()
