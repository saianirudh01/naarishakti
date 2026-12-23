import pytest
from pydantic import ValidationError

from app.catalog import Catalog, Passage, Source, load_retrieval_config
from app.retrieval import Retriever

EXPECTED_PROMPTS = {
    "cycle_tracking": "How can I track my menstrual cycle?",
    "reproductive_health_visit": "What questions can I ask at a reproductive health visit?",
    "first_prenatal_visit": "What can I ask at my first prenatal visit?",
    "perimenopause_changes": "What changes are common during perimenopause?",
    "pcos_overview": "What is PCOS?",
    "cycle_wellness": "How can I track changes in my sleep or energy across my cycle?",
}


@pytest.fixture(scope="module")
def catalog():
    return Catalog.load()


@pytest.fixture(scope="module")
def retriever(catalog):
    # All passages, whatever their approval status: this tests ranking only.
    return Retriever(list(catalog.passages.values()), load_retrieval_config())


def test_prompts_match_the_assignment(catalog):
    assert {p.prompt_id: p.question for p in catalog.prompts.values()} == EXPECTED_PROMPTS


def test_every_topic_has_passages(catalog):
    assert {p.topic for p in catalog.passages.values()} == {
        p.topic for p in catalog.prompts.values()
    }


def source(**changes):
    fields = dict(source_id="s", title="t", publisher="p", url="https://example.org", topic="x",
                  approval_status="approved", review_date="2026-01-01")
    return Source(**{**fields, **changes})


def test_approval_requires_a_review_date():
    with pytest.raises(ValidationError, match="no review_date"):
        source(review_date=None)


def test_passages_must_match_a_known_source_and_its_topic():
    with pytest.raises(ValueError, match="unknown source"):
        Catalog([], [], [Passage(passage_id="p", source_id="s", topic="x", text="t")])
    with pytest.raises(ValueError, match="different topics"):
        Catalog([], [source()], [Passage(passage_id="p", source_id="s", topic="y", text="t")])


@pytest.mark.parametrize("prompt_id", EXPECTED_PROMPTS)
def test_retrieval_returns_up_to_three_passages_on_topic(catalog, retriever, prompt_id):
    prompt = catalog.prompts[prompt_id]
    hits = retriever.search(prompt.question, prompt.topic)
    assert 1 <= len(hits) <= 3
    assert all(h.passage.topic == prompt.topic for h in hits)
    assert [h.relevance for h in hits] == sorted((h.relevance for h in hits), reverse=True)


def test_irrelevant_questions_and_unknown_topics_return_nothing(retriever):
    assert retriever.search("How do I repair a bicycle tyre?", "PCOS") == []
    assert retriever.search("What is PCOS?", "No such topic") == []


def test_an_empty_index_returns_nothing():
    assert Retriever([], load_retrieval_config()).search("What is PCOS?", "PCOS") == []
