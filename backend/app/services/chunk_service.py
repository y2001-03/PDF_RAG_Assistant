from app.schemas.document import ChunkMetadata


class ChunkService:
    def __init__(self, chunk_size: int = 500, overlap: int = 100) -> None:
        if overlap >= chunk_size:
            raise ValueError("chunk overlap must be smaller than chunk size")
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split_pages(self, pages: list[dict], source_file: str) -> list[ChunkMetadata]:
        chunks: list[ChunkMetadata] = []
        step = self.chunk_size - self.overlap
        for page in pages:
            text = " ".join(page["text"].split())
            if not text:
                continue
            for start in range(0, len(text), step):
                end = start + self.chunk_size
                chunk_text = text[start:end].strip()
                if not chunk_text:
                    continue
                chunk_id = f"{source_file}-p{page['page_number']}-c{start}"
                chunks.append(
                    ChunkMetadata(
                        chunk_id=chunk_id,
                        text=chunk_text,
                        page_number=page["page_number"],
                        source_file=source_file,
                    )
                )
                if end >= len(text):
                    break
        return chunks

