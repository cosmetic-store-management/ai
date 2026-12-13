from dataclasses import dataclass, field


@dataclass(frozen=True)
class KnowledgeDocument:
    document_id: str
    text: str
    scope: str = "products"
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class RetrievalResult:
    document: KnowledgeDocument
    score: float

