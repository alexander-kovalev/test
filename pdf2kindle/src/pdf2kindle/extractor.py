from __future__ import annotations

import io
from pathlib import Path
from typing import Iterator

import pypdfium2 as pdfium
from PIL import Image

from .models import EmbeddedImage, Metadata, Page


class PDFExtractor:
    def __init__(self, path: Path, password: str = "") -> None:
        self._path = path
        try:
            self._doc = pdfium.PdfDocument(str(path))
        except Exception as exc:
            raise ValueError(f"Failed to open PDF: {exc}") from exc

        if password:
            try:
                self._doc.unlock(password.encode())
            except Exception as exc:
                raise ValueError(
                    f"Could not decrypt PDF. Check your --password."
                ) from exc

    def metadata(self) -> Metadata:
        title = self._doc.get_metadata_value("Title").strip() or self._path.stem
        author = self._doc.get_metadata_value("Author").strip() or "Unknown"
        return Metadata(
            title=title,
            author=author,
            language="en",
            page_count=len(self._doc),
        )

    def outline(self) -> list[_OutlineEntry]:
        entries: list[_OutlineEntry] = []
        for bookmark in self._doc.get_toc():
            dest = bookmark.get_dest()
            page_idx = dest.page_index if dest is not None else 0
            title = bookmark.get_title() or f"Section {len(entries) + 1}"
            entries.append(_OutlineEntry(title=title, page_index=page_idx))
        return entries

    def pages(self) -> Iterator[Page]:
        for idx in range(len(self._doc)):
            pdfium_page = self._doc[idx]
            textpage = pdfium_page.get_textpage()
            text = textpage.get_text_range().strip()
            images = list(_extract_images(pdfium_page))
            pdfium_page.close()
            yield Page(index=idx, text=text, images=images)

    def render_page(self, idx: int, dpi: int = 150) -> Image.Image:
        page = self._doc[idx]
        scale = dpi / 72
        bitmap = page.render(scale=scale, rotation=0)
        pil_image = bitmap.to_pil()
        page.close()
        return pil_image

    def __len__(self) -> int:
        return len(self._doc)

    def close(self) -> None:
        self._doc.close()

    def __enter__(self) -> "PDFExtractor":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


class _OutlineEntry:
    def __init__(self, title: str, page_index: int) -> None:
        self.title = title
        self.page_index = page_index


def _extract_images(page: pdfium.PdfPage) -> Iterator[EmbeddedImage]:
    for obj in page.get_objects():
        if obj.type == pdfium.raw.FPDF_PAGEOBJ_IMAGE:
            try:
                img_obj = pdfium.PdfImage(obj)
                bitmap = img_obj.get_bitmap()
                pil = bitmap.to_pil()
                buf = io.BytesIO()
                pil.save(buf, format="JPEG", quality=85)
                yield EmbeddedImage(data=buf.getvalue(), ext="jpg")
            except Exception:
                pass
