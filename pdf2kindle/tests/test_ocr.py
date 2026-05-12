from __future__ import annotations

import shutil

import pytest

from pdf2kindle.models import EmbeddedImage, Page
from pdf2kindle.ocr import needs_ocr


def test_needs_ocr_short_text() -> None:
    page = Page(index=0, text="Hi")
    assert needs_ocr(page) is True


def test_needs_ocr_long_text() -> None:
    page = Page(index=0, text="word " * 20)
    assert needs_ocr(page) is False


def test_needs_ocr_whitespace_only() -> None:
    page = Page(index=0, text="   \n\n  ")
    assert needs_ocr(page) is True


@pytest.mark.skipif(
    shutil.which("tesseract") is None,
    reason="Tesseract not installed",
)
def test_ocr_page_returns_string(text_pdf) -> None:
    from PIL import Image

    from pdf2kindle.extractor import PDFExtractor
    from pdf2kindle.ocr import ocr_page

    with PDFExtractor(text_pdf) as ex:
        img = ex.render_page(0, dpi=150)

    result = ocr_page(img, lang="eng")
    assert isinstance(result, str)
    assert len(result) > 0


def test_check_tesseract_raises_when_missing(monkeypatch) -> None:
    monkeypatch.setattr(shutil, "which", lambda _: None)
    from pdf2kindle.ocr import check_tesseract

    with pytest.raises(RuntimeError, match="Tesseract"):
        check_tesseract()
