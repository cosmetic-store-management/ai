from collections.abc import Sequence

from rag.index import KnowledgeIndex
from rag.models import RetrievalResult


class KnowledgeRetriever:
    """Single seam for all RAG retrieval.

    The implementation can later use hybrid SQL/vector search without changing
    agent or business modules.
    """

    def __init__(self, index: KnowledgeIndex | None = None) -> None:
        self._index = index or KnowledgeIndex()

    def search(self, query: str, *, scope: str = "products") -> Sequence[RetrievalResult]:
        return self._index.search(query, scope=scope)

    def replace(self, documents: list) -> None:
        self._index.replace(documents)

