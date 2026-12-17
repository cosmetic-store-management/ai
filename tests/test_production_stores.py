from bootstrap import AISettings
from rag.models import KnowledgeDocument
from rag.qdrant import QdrantIndex


def test_qdrant_index_replaces_and_searches_with_scope() -> None:
    index = QdrantIndex(url=":memory:")
    index.replace(
        [
            KnowledgeDocument(
                document_id="doc-1",
                text="Serum Vitamin C làm sáng da mờ thâm",
                scope="products",
                metadata={"product_id": "p1"},
            ),
            KnowledgeDocument(
                document_id="doc-2",
                text="Chính sách đổi trả trong 7 ngày",
                scope="policies",
            ),
        ]
    )

    product_hits = index.search("serum vitamin c", scope="products", limit=3)
    assert len(product_hits) == 1
    assert product_hits[0].document.document_id == "doc-1"

    policy_hits = index.search("đổi trả", scope="policies", limit=3)
    assert len(policy_hits) == 1
    assert policy_hits[0].document.document_id == "doc-2"


def test_settings_read_postgres_and_qdrant_urls(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://u:p@localhost:5432/cosmetic_shop?schema=public")
    monkeypatch.setenv("QDRANT_URL", "http://localhost:6333")
    settings = AISettings.from_env()
    assert settings.database_url == "postgresql://u:p@localhost:5432/cosmetic_shop?schema=public"
    assert settings.qdrant_url == "http://localhost:6333"
    assert settings.qdrant_collection == "cosmetic_knowledge"
