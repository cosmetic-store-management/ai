from adapters.backend_catalog import BackendCatalogAdapter
from rag.ingest import products_to_documents
from rag.platform import platform_documents
from rag.retrieve import KnowledgeRetriever


class CatalogKnowledgeSync:
    """Builds the AI knowledge projection from the backend catalog."""

    def __init__(
        self,
        catalog: BackendCatalogAdapter,
        retriever: KnowledgeRetriever,
    ) -> None:
        self._catalog = catalog
        self._retriever = retriever

    def sync(self) -> int:
        products = self._catalog.fetch_products(limit=100)
        product_docs = products_to_documents(products)
        self._retriever.replace([*product_docs, *platform_documents()])
        return len(product_docs)
