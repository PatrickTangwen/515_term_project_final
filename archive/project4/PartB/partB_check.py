from pathlib import Path

from z3 import Solver, sat


ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "cot.smt"
SCENARIO_PATH = ROOT / "partB_scenario.smt2"
TEST_MARKER = "; TEST 1"


def load_rule_prefix() -> str:
    model_text = MODEL_PATH.read_text()
    if TEST_MARKER not in model_text:
        raise ValueError(f"Could not find {TEST_MARKER!r} in {MODEL_PATH.name}")
    return model_text.split(TEST_MARKER, 1)[0].rstrip() + "\n"


def main() -> None:
    solver = Solver()
    smt_text = load_rule_prefix() + "\n" + SCENARIO_PATH.read_text()
    solver.from_string(smt_text)

    result = solver.check()
    print(f"check = {result}")
    if result != sat:
        return

    names = [
        "is_dependent",
        "is_qualifying_child",
        "is_qualifying_relative",
        "qc_age",
        "qr_gross_income",
        "qr_support",
    ]
    for name in names:
        solver.push()
        solver.from_string(f"(assert {name})")
        is_true = solver.check() == sat
        solver.pop()
        print(f"{name} = {str(is_true).lower()}")


if __name__ == "__main__":
    main()
