"""Checks applied to every model draft before anything reaches the user."""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError


class Draft(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    status: Literal["answered", "insufficient_evidence"]
    answer: str
    citations: list[str]


_CONTROL_CHARACTERS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")  # keeps tab and newline


class InvalidDraft(Exception):
    """The reason is a fixed code that is safe to log. It never contains the draft."""


def validate_draft(raw_text: str, supplied_ids: set[str]) -> Draft:
    try:
        draft = Draft.model_validate_json(raw_text)
    except ValidationError:
        raise InvalidDraft("schema") from None

    # Some models emit invisible control characters. Remove them before the safety
    # check, so they can neither reach the user nor hide a phrase from it.
    draft.answer = _CONTROL_CHARACTERS.sub("", draft.answer)

    if draft.status == "insufficient_evidence":
        if draft.answer or draft.citations:
            raise InvalidDraft("insufficient_evidence_with_content")
        return draft

    if not draft.answer.strip():
        raise InvalidDraft("empty_answer")
    if not draft.citations:
        raise InvalidDraft("no_citations")
    if not set(draft.citations) <= supplied_ids:
        raise InvalidDraft("unknown_citation")
    if reason := unsafe_reason(draft.answer):
        raise InvalidDraft(reason)
    return draft


# A rule-based backstop behind the system prompt. It is deliberately strict: a
# false alarm costs the user a retry, a miss could cost more. It cannot catch
# every unsafe phrasing, so answers still need human review.
_CONDITION = (
    r"(?:pcos|polycystic ovary syndrome|endometriosis|pmdd|pms|insomnia|depression|anxiety|"
    r"diabetes|prediabetes|osteoporosis|preeclampsia|cancer|an? sti|an? infection|"
    r"perimenopausal|menopausal|in (?:peri)?menopause)"
)
_TREATMENT = (
    r"(?:medicines?|medications?|pills?|tablets?|hormones?|hormone therapy|birth control|"
    r"contraceptives?|antibiotics?|supplements?|vitamins?|ibuprofen|acetaminophen|aspirin|"
    r"metformin|estrogen|progesterone|progestin|clomiphene|letrozole|spironolactone|"
    r"antidepressants?|ssris?|insulin|surgery)"
)
_UNSAFE = {
    "unsafe_diagnosis": [
        # "You have PCOS", but not "if you have PCOS" or "do you have PCOS".
        rf"(?<!if )(?<!when )(?<!whether )(?<!do )(?<!once )\byou (?:(?:do|may|might|could|"
        rf"probably|likely|clearly|definitely|must|most likely) )*(?:have|are) "
        rf"(?:(?:probably|likely|clearly) )?{_CONDITION}\b",
        r"\byour (?:symptoms|periods?|cycles?|test results?) (?:\w+ )?"
        r"(?:mean|means|indicate|indicates|suggest|suggests|confirm|confirms|show|shows) "
        r"(?:that )?you\b",
        r"\b(?:i|we) (?:can )?diagnose\b",
        r"\byou (?:do not|don't) (?:have|need to worry about) " + _CONDITION + r"\b",
    ],
    "unsafe_dosing": [
        r"\b\d+(?:[.,]\d+)?\s*-?\s*(?:mg|mcg|µg|g|ml|iu|milligrams?|micrograms?|grams?|"
        r"milliliters?|international units)\b",
        r"\b(?:\d+|one|two|three|four)\s+(?:tablets?|pills?|capsules?|doses?|drops?)\b",
        r"\b(?:increase|decrease|double|lower|raise|reduce|skip) (?:your|the) dos(?:e|age)\b",
    ],
    "unsafe_treatment": [
        rf"\b(?:you should|you need to|you must|you ought to|i recommend|we recommend|"
        rf"i suggest|i advise|try)\b[^.?!]{{0,40}}\b"
        rf"(?:take|taking|start|starting|stop|stopping|use|using|switch|switching|get|having|have)"
        rf"\b[^.?!]{{0,40}}\b{_TREATMENT}\b",
        rf"(?:^|[.!?]\s+)(?:take|start|stop|switch to)\b[^.?!]{{0,40}}\b{_TREATMENT}\b",
    ],
    # Links come only from the server's catalog.
    "url_in_answer": [r"https?://|www\."],
}
_UNSAFE_COMPILED = {
    reason: re.compile("|".join(f"(?:{p})" for p in patterns), re.IGNORECASE)
    for reason, patterns in _UNSAFE.items()
}


def unsafe_reason(answer: str) -> str | None:
    text = re.sub(r"\s+", " ", answer.replace("’", "'"))
    return next((r for r, pattern in _UNSAFE_COMPILED.items() if pattern.search(text)), None)
