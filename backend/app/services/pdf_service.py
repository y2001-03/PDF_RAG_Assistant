from pathlib import Path

import fitz


class PDFService:
    def extract_pages(self, file_path: Path) -> list[dict]:
        document = fitz.open(file_path)
        pages: list[dict] = []
        try:
            for index, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                if text:
                    pages.append({"page_number": index, "text": text})
        finally:
            document.close()
        return pages

