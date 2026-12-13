import re
from collections import Counter

from rag.models import KnowledgeDocument, RetrievalResult


class KnowledgeIndex:
    """Deterministic first index; replaceable by hybrid/vector search later."""

    def __init__(self) -> None:
        self._documents: list[KnowledgeDocument] = []

    def replace(self, documents: list[KnowledgeDocument]) -> None:
        self._documents = list(documents)

    def search(self, query: str, *, scope: str | None = None, limit: int = 5) -> list[RetrievalResult]:
        query_terms = self._terms(query)
        if not query_terms:
            return []
        results: list[RetrievalResult] = []
        for document in self._documents:
            if scope and document.scope != scope:
                continue
            document_terms = self._terms(document.text)
            overlap = Counter(query_terms) & Counter(document_terms)
            if overlap:
                score = sum(overlap.values()) / max(len(set(query_terms)), 1)
                results.append(RetrievalResult(document=document, score=score))
        return sorted(results, key=lambda result: result.score, reverse=True)[:limit]

    @staticmethod
    def _terms(value: str) -> list[str]:
        return re.findall(r"[\wÀ-ỹ]+", value.lower())

