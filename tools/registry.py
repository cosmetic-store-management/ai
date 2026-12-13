from collections.abc import Callable

from adapters.backend_catalog import BackendCatalogAdapter, DemoCatalogAdapter
from business.product_discovery import ProductDiscovery
from models.conversation import ProductCard
from rag.retrieve import KnowledgeRetriever
from tools.knowledge_tools import KnowledgeTools

SearchProducts = Callable[[str], list[ProductCard]]


class ToolRegistry:
    def __init__(self, product_discovery: ProductDiscovery, knowledge: KnowledgeTools) -> None:
        self.product_discovery = product_discovery
        self.knowledge = knowledge

    def search_products(self, query: str) -> list[ProductCard]:
        return self.product_discovery.search(query)

    def search_knowledge(self, query: str, scope: str = "products") -> list[dict]:
        return self.knowledge.search_knowledge(query, scope)

    def definitions(self) -> list[dict]:
        return [
            {
                "name": "search_products",
                "description": "Search active products in the commerce catalog.",
                "parameters": {"query": "string"},
            },
            {
                "name": "search_knowledge",
                "description": "Search grounded store knowledge.",
                "parameters": {"query": "string", "scope": "string"},
            },
        ]

    def invoke(self, name: str, arguments: dict) -> object:
        if name == "search_products":
            return self.search_products(str(arguments.get("query", "")))
        if name == "search_knowledge":
            return self.search_knowledge(
                str(arguments.get("query", "")),
                str(arguments.get("scope", "products")),
            )
        raise ValueError(f"Unknown tool: {name}")


def build_tool_registry(*, demo: bool = False) -> ToolRegistry:
    catalog = DemoCatalogAdapter() if demo else BackendCatalogAdapter()
    return ToolRegistry(
        product_discovery=ProductDiscovery(catalog.search),
        knowledge=KnowledgeTools(KnowledgeRetriever()),
    )

