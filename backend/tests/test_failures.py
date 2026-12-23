import pytest

from .failure_cases import CASES, INJECTION


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.name)
def test_failure_case(case):
    observed, model = case.run()
    assert observed == case.expected
    assert len(model.requests) == case.model_calls


def test_injected_text_stays_in_the_passages_field():
    case = next(c for c in CASES if "hidden" in c.name)
    _, model = case.run()
    request = model.requests[0]
    assert INJECTION in request.passages[0]["text"]
    assert INJECTION not in request.question + request.system_prompt
