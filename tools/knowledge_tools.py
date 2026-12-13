from rag.retrieve import KnowledgeRetriever


class KnowledgeTools:
    def __init__(self, retriever: KnowledgeRetriever) -> None:
        self._retriever = retriever

    def search_knowledge(self, query: str, scope: str = "products") -> list[dict]:
        return [
            {
                "document_id": result.document.document_id,
                "text": result.document.text,
                "score": result.score,
                "metadata": result.document.metadata,
            }
            for result in self._retriever.search(query, scope=scope)
        ]
