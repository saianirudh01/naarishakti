import json

import pytest

from scripts.compare_models import build_requests, render, run_models

from .synthetic import FakeModel, draft, make_catalog, make_retriever

RATE = {"input_per_million": 1, "output_per_million": 5, "source_url": "https://example.org",
        "date_checked": "2026-01-01"}


class Abstainer(FakeModel):
    """Abstains when the passages do not mention the condition being asked about."""

    def generate(self, request):
        off_topic = "PCOS" in request.question and "PCOS" not in request.passages[0]["text"]
        self.reply = draft("insufficient_evidence", "") if off_topic else None
        return super().generate(request)


def test_comparison_uses_identical_requests_and_reports_measured_values():
    catalog = make_catalog()
    models = {"a:good": Abstainer(), "b:bad": FakeModel(draft(citations=["invented"]))}
    results = run_models(models, build_requests(catalog, make_retriever(catalog)))
    good, bad = models.values()
    assert good.requests == bad.requests
    assert len(good.requests) == 7

    text = render(results, {"a:good": RATE}, "now")
    good_part, bad_part = text.split("## b:bad")
    assert "Abstains when evidence is missing: Pass" in good_part
    # 100 input tokens at $1/M plus 20 output tokens at $5/M, for 100 answers.
    assert "$0.0200 per 100 answers" in good_part
    assert "Mark day one on a calendar. | `syn-cycle_tracking`: Synthetic passage." in good_part
    assert "Abstains when evidence is missing: **Fail**" in bad_part
    assert "rejected: unknown_citation | Pass | **Fail**" not in good_part
    assert "Rate not recorded" in bad_part
    json.dumps(results)


def test_comparison_refuses_to_run_without_approved_sources():
    catalog = make_catalog(status="pending")
    with pytest.raises(SystemExit, match="Approve sources first"):
        build_requests(catalog, make_retriever(catalog))
