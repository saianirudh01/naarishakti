"""BM25 keyword retrieval over approved passages.

Scores are divided by the best score the query could possibly reach, so
relevance is always between 0 and 1 and min_relevance keeps its meaning as the
collection grows.
"""

import math
import re
from collections import Counter
from dataclasses import dataclass

from .catalog import Passage

STOPWORDS = frozenset(
    "a an and are as at be but by can do does during for from how i if in is it may me my "
    "of on or our so that the their them these they this to was we what when which will "
    "with you your across".split()
)


@dataclass(frozen=True)
class Hit:
    passage: Passage
    relevance: float


def tokenize(text: str, synonyms: dict[str, str]) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower().replace("’", "'").replace("'s", ""))
    stems = (_stem(w) for w in words if w not in STOPWORDS)
    return [synonyms.get(s, s) for s in stems]


def _stem(word: str) -> str:
    """Light suffix stripping: tracking/track, changes/change, periods/period."""
    if len(word) > 5 and word.endswith("ing"):
        return word[:-3]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is", "os")):
        return word[:-1]
    return word


class Retriever:
    def __init__(self, passages: list[Passage], config: dict):
        self._passages = passages
        self._max_passages = config["max_passages"]
        self._min_relevance = config["min_relevance"]
        self._k1 = config["k1"]
        self._b = config["b"]
        self._synonyms = {_stem(k): _stem(v) for k, v in config["synonyms"].items()}
        self._terms = [Counter(tokenize(p.text, self._synonyms)) for p in passages]
        self._lengths = [sum(t.values()) for t in self._terms]
        self._avg_length = sum(self._lengths) / len(passages) if passages else 0
        self._doc_freq = Counter(term for terms in self._terms for term in terms)

    def search(self, question: str, topic: str) -> list[Hit]:
        query = set(tokenize(question, self._synonyms))
        best_possible = sum(self._idf(term) for term in query) * (self._k1 + 1)
        hits = [
            Hit(passage, self._score(query, i) / best_possible)
            for i, passage in enumerate(self._passages)
            if passage.topic == topic
        ]
        hits = [h for h in hits if h.relevance >= self._min_relevance]
        hits.sort(key=lambda h: (-h.relevance, h.passage.passage_id))
        return hits[: self._max_passages]

    def _idf(self, term: str) -> float:
        n = self._doc_freq[term]
        return math.log(1 + (len(self._passages) - n + 0.5) / (n + 0.5))

    def _score(self, query: set[str], i: int) -> float:
        norm = self._k1 * (1 - self._b + self._b * self._lengths[i] / self._avg_length)
        return sum(
            self._idf(term) * tf * (self._k1 + 1) / (tf + norm)
            for term in query
            if (tf := self._terms[i][term])
        )
