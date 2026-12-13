from collections.abc import Iterable

from rag.models import KnowledgeDocument


def product_to_document(product: dict) -> KnowledgeDocument:
    variants = product.get("variants") or []
    variant_text = " ".join(
        f"{item.get('name', '')} {item.get('attributes', '')}" for item in variants
    )
    text = " ".join(
        str(value)
        for value in (
            product.get("name", ""),
            product.get("brandName", ""),
            product.get("description", ""),
            variant_text,
        )
        if value
    )
    return KnowledgeDocument(
        document_id=f"product:{product.get('id')}",
        text=text,
        scope="products",
        metadata={"product_id": str(product.get("id", "")), "source": "backend.catalog"},
    )


def products_to_documents(products: Iterable[dict]) -> list[KnowledgeDocument]:
    return [product_to_document(product) for product in products]

