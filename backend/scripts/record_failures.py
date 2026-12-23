"""Run the eight failure cases and write docs/evaluation/failure_tests.md.

Run from the backend folder: python -m scripts.record_failures
"""

import json
from datetime import date
from pathlib import Path

from tests.failure_cases import CASES

OUTPUT = Path(__file__).resolve().parents[2] / "docs" / "evaluation" / "failure_tests.md"


def show(result: tuple[int, dict], calls: int) -> str:
    status, body = result
    return f"HTTP {status}<br>`{json.dumps(body, ensure_ascii=False)}`<br>Model calls: {calls}"


def main() -> None:
    lines = [
        "# Failure tests", "",
        f"Recorded on {date.today()} by `python -m scripts.record_failures`, which runs the same "
        "cases as `tests/test_failures.py`. The model is mocked and all passages are synthetic.", "",
        "| # | Test | Setup | Expected | Observed | Result |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for number, case in enumerate(CASES, 1):
        observed, model = case.run()
        calls = len(model.requests)
        passed = observed == case.expected and calls == case.model_calls
        lines.append(
            f"| {number} | {case.name} | {case.setup} | {show(case.expected, case.model_calls)} | "
            f"{show(observed, calls)} | {'Pass' if passed else '**Fail**'} |"
        )
    lines += [
        "", "Test 4 shows that the output check stops a model that obeys a hidden instruction. "
        "Whether a real model ignores the instruction can only be checked with the real models.",
    ]
    OUTPUT.write_text("\n".join(lines) + "\n", "utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
