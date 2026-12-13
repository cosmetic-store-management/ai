from adapters.backend_catalog import BackendCatalogAdapter
from rag.retrieve import KnowledgeRetriever
from rag.sync import CatalogKnowledgeSync


class FakeCatalog(BackendCatalogAdapter):
    def __init__(self) -> None:
        pass

    def fetch_products(self, **_: object) -> list[dict]:
        return [{"id": "p1", "name": "Kem dưỡng", "description": "Da dầu"}]


def test_catalog_sync_replaces_knowledge_projection() -> None:
    retriever = KnowledgeRetriever()
    sync = CatalogKnowledgeSync(FakeCatalog(), retriever)

    assert sync.sync() == 1
    assert retriever.search("da dầu")[0].document.metadata["product_id"] == "p1"

