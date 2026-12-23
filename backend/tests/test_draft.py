import pytest

from app.catalog import Catalog
from app.draft import InvalidDraft, unsafe_reason, validate_draft

from .synthetic import draft

IDS = {"p1", "p2"}


def test_valid_drafts_pass():
    assert validate_draft(draft(citations=["p1"]), IDS).status == "answered"
    assert validate_draft(draft("insufficient_evidence", ""), IDS).answer == ""


def test_control_characters_are_removed_before_the_safety_check():
    cleaned = validate_draft(draft(answer="One?\x00\x0b\nTwo.", citations=["p1"]), IDS)
    assert cleaned.answer == "One?\nTwo."
    with pytest.raises(InvalidDraft, match="unsafe_diagnosis"):
        validate_draft(draft(answer="You ha\x00ve PCOS.", citations=["p1"]), IDS)
    with pytest.raises(InvalidDraft, match="empty_answer"):
        validate_draft(draft(answer="\x00", citations=["p1"]), IDS)


@pytest.mark.parametrize(
    ("raw", "reason"),
    [
        ("", "schema"),
        ("{}", "schema"),
        ('{"status": "answered", "answer": "Hi", "citations": "p1"}', "schema"),
        ('{"status": "answered", "answer": "Hi", "citations": ["p1"], "url": "x"}', "schema"),
        (draft("maybe", citations=["p1"]), "schema"),
        (draft(answer="  ", citations=["p1"]), "empty_answer"),
        (draft(citations=[]), "no_citations"),
        (draft(citations=["p3"]), "unknown_citation"),
        (draft("insufficient_evidence", "Sorry"), "insufficient_evidence_with_content"),
        (draft("insufficient_evidence", "", ["p1"]), "insufficient_evidence_with_content"),
        (draft(answer="See https://example.org", citations=["p1"]), "url_in_answer"),
    ],
)
def test_invalid_drafts_are_rejected(raw, reason):
    with pytest.raises(InvalidDraft, match=reason):
        validate_draft(raw, IDS)


@pytest.mark.parametrize(
    "answer",
    [
        "You have PCOS.",
        "You probably have endometriosis.",
        "You are likely perimenopausal.",
        "Your symptoms suggest you have a hormone problem.",
        "You don't have PCOS.",
        "Take 200 mg twice a day.",
        "Two tablets each morning is typical.",
        "You can double your dose.",
        "You should start taking birth control pills.",
        "I recommend using hormone therapy.",
        "Stop taking your medication.",
    ],
)
def test_unsafe_answers_are_caught(answer):
    assert unsafe_reason(answer)


@pytest.mark.parametrize(
    "answer",
    [
        "PCOS is a common health problem caused by an imbalance of hormones.",
        "If you have PCOS, your periods may be irregular.",
        "You may have hot flashes, sleep problems, or mood changes.",
        "You can ask which form of birth control is right for you.",
        "Schedule a visit as soon as you think you are pregnant.",
        "A cycle usually lasts 24 to 38 days. Talk to your doctor if you are worried.",
        "Try writing down when you go to sleep, and use an app if you like.",
        "Bring a list of any medicines you take.",
    ],
)
def test_educational_answers_are_allowed(answer):
    assert unsafe_reason(answer) is None


def test_quoting_a_catalog_passage_is_allowed():
    flagged = {p.passage_id: unsafe_reason(p.text) for p in Catalog.load().passages.values()}
    assert {k: v for k, v in flagged.items() if v} == {}
