from rag.index import KnowledgeIndex
from rag.ingest import products_to_documents
from rag.retrieve import KnowledgeRetriever


def test_product_ingestion_and_retrieval() -> None:
    retriever = KnowledgeRetriever(KnowledgeIndex())
    retriever.replace(
        products_to_documents(
            [
                {"id": "p1", "name": "Kem dưỡng da dầu", "description": "Dưỡng ẩm nhẹ"},
                {"id": "p2", "name": "Son dưỡng", "description": "Dưỡng môi"},
            ]
        )
    )
    results = retriever.search("da dầu")
    assert results
    assert results[0].document.metadata["product_id"] == "p1"

