from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int | None = Field(default=None, ge=1, le=20)


class SourceItem(BaseModel):
    source_file: str
    page_number: int
    chunk_id: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceItem]

