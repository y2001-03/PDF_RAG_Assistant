from pydantic import BaseModel


class ChunkMetadata(BaseModel):
    chunk_id: str
    text: str
    page_number: int
    source_file: str


class UploadResponse(BaseModel):
    document_id: str
    file_name: str
    chunks_count: int
    message: str

