from functools import lru_cache

from app.services.chunk_service import ChunkService
from app.services.document_service import DocumentService
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.pdf_service import PDFService
from app.services.rag_service import RAGService
from app.services.settings import get_settings
from app.vectorstore.faiss_store import FAISSStore


@lru_cache
def get_vector_store() -> FAISSStore:
    settings = get_settings()
    return FAISSStore(
        index_path=settings.faiss_index_path,
        metadata_path=settings.faiss_metadata_path,
    )


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(get_settings())


@lru_cache
def get_llm_service() -> LLMService:
    return LLMService(get_settings())


@lru_cache
def get_chunk_service() -> ChunkService:
    settings = get_settings()
    return ChunkService(chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)


def get_document_service() -> DocumentService:
    return DocumentService(
        settings=get_settings(),
        pdf_service=PDFService(),
        chunk_service=get_chunk_service(),
        embedding_service=get_embedding_service(),
        vector_store=get_vector_store(),
    )


def get_rag_service() -> RAGService:
    return RAGService(
        settings=get_settings(),
        embedding_service=get_embedding_service(),
        llm_service=get_llm_service(),
        vector_store=get_vector_store(),
    )

