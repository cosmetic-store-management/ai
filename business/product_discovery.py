from models.conversation import ProductCard
from collections.abc import Callable


class ProductDiscovery:
    def __init__(self, search_catalog: Callable[[str], list[ProductCard]]) -> None:
        self._search_catalog = search_catalog

    def search(self, query: str) -> list[ProductCard]:
        return self._search_catalog(query)

