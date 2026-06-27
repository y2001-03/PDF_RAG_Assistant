import hashlib
import logging

from openai import OpenAI

from app.services.settings import Settings


logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = None
        if settings.dashscope_api_key:
            self.client = OpenAI(
                api_key=settings.dashscope_api_key,
                base_url=settings.dashscope_base_url,
            )
        logger.info("Embedding mode: %s", "real" if self.client else "mock")

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if not self.client:
            return [self._mock_embedding(text) for text in texts]

        try:
            response = self.client.embeddings.create(
                model=self.settings.embedding_model,
                input=texts,
            )
            logger.info("Embedding mode: real")
            return [item.embedding for item in response.data]
        except Exception as exc:
            logger.warning("Embedding mode: mock, fallback reason: %s", exc)
            return [self._mock_embedding(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]

    def _mock_embedding(self, text: str, dims: int = 128) -> list[float]:
        vector = [0.0] * dims
        tokens = text.lower().split()
        if not tokens:
            return vector
        for token in tokens:
            digest = hashlib.md5(token.encode("utf-8")).hexdigest()
            slot = int(digest[:8], 16) % dims
            vector[slot] += 1.0
        norm = sum(value * value for value in vector) ** 0.5 or 1.0
        return [value / norm for value in vector]
