import hashlib
import math
import re
from typing import Protocol
from uuid import NAMESPACE_URL, uuid5

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    FilterSelector,
    MatchValue,
    PointStruct,
    VectorParams,
)

from rag.models import KnowledgeDocument, RetrievalResult


class Embedder(Protocol):
    dimension: int

    def embed(self, text: str) -> list[float]: ...


class HashEmbedder:
    """Deterministic local embedding fallback when no embedding API key is configured."""

    def __init__(self, dimension: int = 128) -> None:
        self.dimension = dimension

    def embed(self, text: str) -> list[float]:
        vec = [0.0] * self.dimension
        terms = re.findall(r"[\wÀ-ỹ]+", text.lower())
        if not terms:
            return vec
        for term in terms:
            digest = hashlib.sha256(term.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "big") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vec[idx] += sign
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]


class OpenAIEmbedder:
    """Embedding adapter powered by OpenAI embeddings API."""

    def __init__(
        self,
        api_key: str,
        model: str = "text-embedding-3-small",
        base_url: str | None = None,
        dimension: int = 1536,
    ) -> None:
        from openai import OpenAI

        self._client = OpenAI(api_key=api_key, base_url=base_url)
        self._model = model
        self.dimension = dimension

    def embed(self, text: str) -> list[float]:
        response = self._client.embeddings.create(input=text or " ", model=self._model)
        return list(response.data[0].embedding)


class QdrantIndex:
    """Vector knowledge index backed by Qdrant."""

    def __init__(
        self,
        *,
        url: str | None = None,
        collection: str = "cosmetic_knowledge",
        embedder: Embedder | None = None,
        client: QdrantClient | None = None,
    ) -> None:
        if client is not None:
            self._client = client
        elif url == ":memory:" or not url:
            self._client = QdrantClient(":memory:")
        else:
            self._client = QdrantClient(url=url, timeout=60, check_compatibility=False)
        self._collection = collection
        self._embedder = embedder or HashEmbedder()

    def replace(self, documents: list[KnowledgeDocument]) -> None:
        if not self._client.collection_exists(self._collection):
            self._client.create_collection(
                collection_name=self._collection,
                vectors_config=VectorParams(size=self._embedder.dimension, distance=Distance.COSINE),
            )
        else:
            self._client.delete(
                collection_name=self._collection,
                points_selector=FilterSelector(filter=Filter()),
            )
        if not documents:
            return
        points = [
            PointStruct(
                id=str(uuid5(NAMESPACE_URL, doc.document_id)),
                vector=self._embedder.embed(doc.text),
                payload={
                    "document_id": doc.document_id,
                    "scope": doc.scope,
                    "text": doc.text,
                    "metadata": doc.metadata,
                },
            )
            for doc in documents
        ]
        self._client.upsert(collection_name=self._collection, points=points)

    def search(self, query: str, *, scope: str | None = None, limit: int = 5) -> list[RetrievalResult]:
        if not query.strip() or not self._client.collection_exists(self._collection):
            return []
        query_filter = (
            Filter(must=[FieldCondition(key="scope", match=MatchValue(value=scope))])
            if scope
            else None
        )
        response = self._client.query_points(
            collection_name=self._collection,
            query=self._embedder.embed(query),
            query_filter=query_filter,
            limit=limit,
        )
        results: list[RetrievalResult] = []
        for point in response.points:
            payload = point.payload or {}
            doc = KnowledgeDocument(
                document_id=str(payload.get("document_id", "")),
                text=str(payload.get("text", "")),
                scope=str(payload.get("scope", "products")),
                metadata=dict(payload.get("metadata") or {}),
            )
            results.append(RetrievalResult(document=doc, score=float(point.score)))
        return results
