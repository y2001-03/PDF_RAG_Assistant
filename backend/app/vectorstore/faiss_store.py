import json
from pathlib import Path
from typing import Any

import faiss
import numpy as np

from app.schemas.document import ChunkMetadata


class FAISSStore:
    def __init__(self, index_path: Path, metadata_path: Path) -> None:
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.index: faiss.IndexFlatL2 | None = None
        self.metadata: list[dict[str, Any]] = []
        self.dimension: int | None = None
        self._load()

    def add_embeddings(
        self, embeddings: list[list[float]], chunks: list[ChunkMetadata]
    ) -> None:
        if not embeddings:
            return
        matrix = np.array(embeddings, dtype="float32")
        if matrix.ndim != 2:
            raise ValueError("embeddings must be a 2D matrix")

        if self.index is None:
            self.dimension = matrix.shape[1]
            self.index = faiss.IndexFlatL2(self.dimension)
        elif matrix.shape[1] != self.dimension:
            raise ValueError("embedding dimension does not match existing FAISS index")

        start_id = len(self.metadata)
        self.index.add(matrix)
        for offset, chunk in enumerate(chunks):
            self.metadata.append(
                {
                    "vector_id": start_id + offset,
                    "chunk_id": chunk.chunk_id,
                    "text": chunk.text,
                    "page_number": chunk.page_number,
                    "source_file": chunk.source_file,
                }
            )
        self._save()

    def replace_embeddings(
        self, embeddings: list[list[float]], chunks: list[ChunkMetadata]
    ) -> None:
        self.clear()
        self.add_embeddings(embeddings=embeddings, chunks=chunks)

    def clear(self) -> None:
        self.index = None
        self.metadata = []
        self.dimension = None
        if self.index_path.exists():
            self.index_path.unlink()
        if self.metadata_path.exists():
            self.metadata_path.unlink()

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        if self.index is None or not self.metadata:
            return []
        query = np.array([query_embedding], dtype="float32")
        distances, indices = self.index.search(query, min(top_k, len(self.metadata)))
        results: list[dict[str, Any]] = []
        for distance, index in zip(distances[0], indices[0]):
            if index < 0:
                continue
            record = dict(self.metadata[index])
            record["score"] = float(distance)
            results.append(record)
        return results

    def _load(self) -> None:
        if self.index_path.exists() and self.metadata_path.exists():
            self.index = faiss.read_index(str(self.index_path))
            self.dimension = self.index.d
            self.metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))

    def _save(self) -> None:
        if self.index is None:
            return
        faiss.write_index(self.index, str(self.index_path))
        self.metadata_path.write_text(
            json.dumps(self.metadata, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
