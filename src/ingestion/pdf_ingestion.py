from __future__ import annotations

from pathlib import Path
from typing import BinaryIO

import pymupdf


class PDFIngestionService:
    def __init__(self, storage_dir: str | Path | None = None):
        base_dir = storage_dir or Path(__file__).resolve().parents[2] / "data" / "raw"
        self.storage_dir = Path(base_dir)

    def extract_text(self, uploaded_file: BinaryIO | None) -> str:
        if uploaded_file is None:
            return ""

        try:
            pdf_bytes = uploaded_file.getvalue()
            document = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            pages = [page.get_text() for page in document]
            document.close()
            text = "\n\n".join(page for page in pages if page.strip())
            return text.strip()
        except Exception:
            return ""

    def save_pdf(self, uploaded_file: BinaryIO | None) -> str:
        if uploaded_file is None:
            return ""

        self.storage_dir.mkdir(parents=True, exist_ok=True)
        safe_name = uploaded_file.name.replace(" ", "_")
        target_path = self.storage_dir / safe_name

        with open(target_path, "wb") as file_handle:
            file_handle.write(uploaded_file.getvalue())

        return safe_name
