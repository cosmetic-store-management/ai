from dataclasses import dataclass
from importlib.util import find_spec
import os

from adapters.backend_catalog import BackendCatalogAdapter, DemoCatalogAdapter
from adapters.langchain_openai import LangChainOpenAIAdapter
from agent.shopping_agent import DEFAULT_SYSTEM_PROMPT, ShoppingAgent
from business.product_discovery import ProductDiscovery
from conversation.postgres import PostgresConversationStore
from conversation.store import ConversationStore, SqliteConversationStore
from guardrails.policy import GuardrailPolicy
from rag.platform import platform_documents
from rag.qdrant import HashEmbedder, OpenAIEmbedder, QdrantIndex
from rag.retrieve import KnowledgeRetriever
from rag.sync import CatalogKnowledgeSync
from tools.knowledge_tools import KnowledgeTools
from tools.registry import ToolRegistry


@dataclass(frozen=True)
class AISettings:
    backend_url: str = "http://localhost:5000"
    catalog_mode: str = "backend"
    database_url: str | None = None
    state_db: str | None = None
    qdrant_url: str | None = None
    qdrant_collection: str = "cosmetic_knowledge"
    embedding_model: str = "text-embedding-3-small"
    llm_provider: str | None = None
    llm_api_key: str | None = None
    llm_base_url: str | None = None
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.2
    sync_interval_seconds: int = 300
    max_history_messages: int = 10

    @classmethod
    def from_env(cls) -> "AISettings":
        return cls(
            backend_url=os.getenv("BACKEND_URL", "http://localhost:5000").rstrip("/"),
            catalog_mode=os.getenv("AI_CATALOG_MODE", "backend"),
            database_url=os.getenv("AI_DATABASE_URL") or os.getenv("DATABASE_URL") or None,
            state_db=os.getenv("AI_STATE_DB") or None,
            qdrant_url=os.getenv("QDRANT_URL") or None,
            qdrant_collection=os.getenv("QDRANT_COLLECTION", "cosmetic_knowledge"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
            llm_provider=os.getenv("AI_LLM_PROVIDER") or None,
            llm_api_key=os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY") or None,
            llm_base_url=os.getenv("OPENAI_BASE_URL") or os.getenv("LLM_BASE_URL") or None,
            llm_model=os.getenv("OPENAI_MODEL") or os.getenv("LLM_MODEL") or "gpt-4o-mini",
            sync_interval_seconds=int(os.getenv("AI_SYNC_INTERVAL_SECONDS", "300")),
            max_history_messages=int(os.getenv("AI_MAX_HISTORY_MESSAGES", "10")),
        )

    def validate(self) -> None:
        if self.llm_provider == "langchain-openai" and not self.llm_api_key:
            raise ValueError(
                "OPENAI_API_KEY or LLM_API_KEY is required when AI_LLM_PROVIDER=langchain-openai"
            )


@dataclass
class AIRuntime:
    settings: AISettings
    tools: ToolRegistry
    conversations: ConversationStore | None
    llm: LangChainOpenAIAdapter | None
    shopping_agent: ShoppingAgent
    knowledge_sync: CatalogKnowledgeSync | None = None


def build_catalog_adapter(
    *, demo: bool = False, settings: AISettings | None = None
) -> BackendCatalogAdapter | DemoCatalogAdapter:
    if demo:
        return DemoCatalogAdapter()
    cfg = settings or AISettings.from_env()
    return BackendCatalogAdapter(base_url=cfg.backend_url)


def build_knowledge_retriever(settings: AISettings) -> KnowledgeRetriever:
    if not settings.qdrant_url:
        return KnowledgeRetriever()
    # Do not let a configured-but-unavailable LLM credential make local RAG
    # depend on the remote provider. Remote embeddings are opt-in together
    # with the active LLM provider; otherwise Qdrant uses HashEmbedder.
    use_openai = bool(
        settings.llm_provider == "langchain-openai"
        and settings.llm_api_key
        and find_spec("openai") is not None
    )
    embedder = (
        OpenAIEmbedder(
            api_key=settings.llm_api_key or "",
            model=settings.embedding_model,
            base_url=settings.llm_base_url,
        )
        if use_openai
        else HashEmbedder()
    )
    index = QdrantIndex(
        url=settings.qdrant_url,
        collection=settings.qdrant_collection,
        embedder=embedder,
    )
    return KnowledgeRetriever(index=index)


def build_tool_registry(
    *,
    demo: bool = False,
    settings: AISettings | None = None,
    retriever: KnowledgeRetriever | None = None,
) -> ToolRegistry:
    catalog = build_catalog_adapter(demo=demo, settings=settings)
    active_retriever = retriever
    if active_retriever is None:
        active_retriever = KnowledgeRetriever()
        active_retriever.replace(platform_documents())
    return ToolRegistry(
        product_discovery=ProductDiscovery(catalog.search),
        knowledge=KnowledgeTools(active_retriever),
        catalog=catalog,
    )


def build_llm_adapter(settings: AISettings) -> LangChainOpenAIAdapter | None:
    if settings.llm_provider != "langchain-openai":
        return None
    return LangChainOpenAIAdapter(
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
    )


def build_conversation_store(settings: AISettings) -> ConversationStore | None:
    if settings.database_url:
        return PostgresConversationStore(settings.database_url)
    if settings.state_db:
        return SqliteConversationStore(settings.state_db)
    return None


def bootstrap_runtime(
    *, demo: bool | None = None, settings: AISettings | None = None
) -> AIRuntime:
    cfg = settings or AISettings.from_env()
    cfg.validate()
    use_demo = demo if demo is not None else (cfg.catalog_mode == "demo")
    catalog = build_catalog_adapter(demo=use_demo, settings=cfg)
    retriever = build_knowledge_retriever(cfg)
    # Platform policy is static curated knowledge and must be available even
    # when the backend catalog is still starting or temporarily unavailable.
    # CatalogKnowledgeSync later replaces this projection with products + the
    # same platform documents atomically.
    retriever.replace(platform_documents())
    tools = ToolRegistry(
        product_discovery=ProductDiscovery(catalog.search),
        knowledge=KnowledgeTools(retriever),
        catalog=catalog,
    )
    knowledge_sync = (
        CatalogKnowledgeSync(catalog=catalog, retriever=retriever)
        if isinstance(catalog, BackendCatalogAdapter)
        else None
    )
    conversations = build_conversation_store(cfg)
    llm = build_llm_adapter(cfg)
    shopping_agent = ShoppingAgent(
        tools=tools,
        llm=llm,
        conversations=conversations,
        guardrails=GuardrailPolicy(),
        system_prompt=DEFAULT_SYSTEM_PROMPT,
        max_history_messages=cfg.max_history_messages,
    )
    return AIRuntime(
        settings=cfg,
        tools=tools,
        conversations=conversations,
        llm=llm,
        shopping_agent=shopping_agent,
        knowledge_sync=knowledge_sync,
    )
