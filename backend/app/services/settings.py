from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "PDF RAG Assistant"
    api_v1_prefix: str = "/api/v1"
    debug: bool = True

    dashscope_api_key: str | None = Field(default=None, alias="DASHSCOPE_API_KEY")
    dashscope_base_url: str = Field(
        default="https://dashscope.aliyuncs.com/compatible-mode/v1",
        alias="DASHSCOPE_BASE_URL",
    )
    llm_model: str = Field(default="qwen-plus", alias="LLM_MODEL")
    embedding_model: str = Field(
        default="text-embedding-v4", alias="EMBEDDING_MODEL"
    )

    chunk_size: int = Field(default=500, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=100, alias="CHUNK_OVERLAP")
    retrieval_top_k: int = Field(default=5, alias="RETRIEVAL_TOP_K")

    uploads_dir: Path = Field(
        default=BASE_DIR / "backend" / "storage" / "uploads", alias="UPLOADS_DIR"
    )
    faiss_index_path: Path = Field(
        default=BASE_DIR / "backend" / "storage" / "indexes" / "faiss.index",
        alias="FAISS_INDEX_PATH",
    )
    faiss_metadata_path: Path = Field(
        default=BASE_DIR / "backend" / "storage" / "indexes" / "faiss_metadata.json",
        alias="FAISS_METADATA_PATH",
    )

    @field_validator("debug", mode="before")
    @classmethod
    def normalize_debug(cls, value: object) -> object:
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"release", "production", "prod"}:
                return False
            if normalized in {"debug", "development", "dev"}:
                return True
        return value

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    settings.faiss_index_path.parent.mkdir(parents=True, exist_ok=True)
    return settings
