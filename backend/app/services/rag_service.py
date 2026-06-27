from app.schemas.chat import AskResponse, SourceItem
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.settings import Settings
from app.vectorstore.faiss_store import FAISSStore


class RAGService:
    def __init__(
        self,
        settings: Settings,
        embedding_service: EmbeddingService,
        llm_service: LLMService,
        vector_store: FAISSStore,
    ) -> None:
        self.settings = settings
        self.embedding_service = embedding_service
        self.llm_service = llm_service
        self.vector_store = vector_store

    def ask(self, question: str, top_k: int | None = None) -> AskResponse:
        effective_top_k = top_k or self.settings.retrieval_top_k
        query_embedding = self.embedding_service.embed_query(question)
        results = self.vector_store.search(query_embedding=query_embedding, top_k=effective_top_k)
        answer = self.llm_service.answer(question=question, contexts=results)
        sources = [
            SourceItem(
                source_file=item["source_file"],
                page_number=item["page_number"],
                chunk_id=item["chunk_id"],
            )
            for item in results
        ]
        return AskResponse(answer=answer, sources=sources)

