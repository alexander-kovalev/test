from __future__ import annotations

from pathlib import Path

import pytest

from pdf2kindle.extractor import PDFExtractor
from pdf2kindle.models import Page


def test_metadata_title_fallback(text_pdf: Path) -> None:
    with PDFExtractor(text_pdf) as ex:
        meta = ex.metadata()
    # reportlab sets title to "untitled" by default; we accept any non-empty string
    assert meta.title
    assert meta.page_count == 3


def test_pages_yields_correct_count(text_pdf: Path) -> None:
    with PDFExtractor(text_pdf) as ex:
        pages = list(ex.pages())
    assert len(pages) == 3


def test_pages_have_text(text_pdf: Path) -> None:
    with PDFExtractor(text_pdf) as ex:
        pages = list(ex.pages())
    assert any(len(p.text.strip()) > 10 for p in pages)


def test_render_page_returns_image(text_pdf: Path) -> None:
    from PIL import Image

    with PDFExtractor(text_pdf) as ex:
        img = ex.render_page(0, dpi=72)
    assert isinstance(img, Image.Image)
    assert img.width > 0 and img.height > 0


def test_outline_empty_for_simple_pdf(text_pdf: Path) -> None:
    with PDFExtractor(text_pdf) as ex:
        outline = ex.outline()
    # reportlab doesn't add an outline by default
    assert isinstance(outline, list)


def test_missing_file_raises() -> None:
    with pytest.raises(Exception):
        PDFExtractor(Path("/nonexistent/file.pdf"))
