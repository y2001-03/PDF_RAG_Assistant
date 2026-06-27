import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.schemas.document import UploadResponse
from app.services.chunk_service import ChunkService
from app.services.embedding_service import EmbeddingService
from app.services.pdf_service import PDFService
from app.services.settings import Settings
from app.vectorstore.faiss_store import FAISSStore


class DocumentService:
    def __init__(
        self,
        settings: Settings,
        pdf_service: PDFService,
        chunk_service: ChunkService,
        embedding_service: EmbeddingService,
        vector_store: FAISSStore,
    ) -> None:
        self.settings = settings
        self.pdf_service = pdf_service
        self.chunk_service = chunk_service
        self.embedding_service = embedding_service
        self.vector_store = vector_store

    async def upload_pdf(self, file: UploadFile) -> UploadResponse:
        if file.content_type not in {"application/pdf", "application/octet-stream"}:
            raise ValueError("only PDF files are supported")

        document_id = uuid.uuid4().hex
        filename = file.filename or f"{document_id}.pdf"
        saved_path = self.settings.uploads_dir / f"{document_id}-{filename}"
        await self._save_upload(file=file, destination=saved_path)

        pages = self.pdf_service.extract_pages(saved_path)
        chunks = self.chunk_service.split_pages(pages=pages, source_file=filename)
        embeddings = self.embedding_service.embed_texts([chunk.text for chunk in chunks])
        self.vector_store.replace_embeddings(embeddings=embeddings, chunks=chunks)
        self._cleanup_previous_uploads(keep_file=saved_path)

        return UploadResponse(
            document_id=document_id,
            file_name=filename,
            chunks_count=len(chunks),
            message="PDF uploaded, parsed, and indexed successfully.",
        )

    async def _save_upload(self, file: UploadFile, destination: Path) -> None:
        with destination.open("wb") as output:
            shutil.copyfileobj(file.file, output)
        await file.close()

    def _cleanup_previous_uploads(self, keep_file: Path) -> None:
        for path in self.settings.uploads_dir.glob("*.pdf"):
            if path != keep_file:
                path.unlink(missing_ok=True)
