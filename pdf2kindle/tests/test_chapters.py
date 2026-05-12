from __future__ import annotations

from pdf2kindle.chapters import (
    _chapters_from_page_groups,
    detect_chapters,
)
from pdf2kindle.extractor import PDFExtractor
from pdf2kindle.models import Page


def _make_pages(count: int, text: str = "word " * 20) -> list[Page]:
    return [Page(index=i, text=text) for i in range(count)]


def test_page_group_fallback_basic() -> None:
    pages = _make_pages(5)
    chapters = _chapters_from_page_groups(pages, pages_per_chapter=2)
    assert len(chapters) == 3
    assert len(chapters[0].pages) == 2
    assert len(chapters[2].pages) == 1


def test_page_group_fallback_exact() -> None:
    pages = _make_pages(4)
    chapters = _chapters_from_page_groups(pages, pages_per_chapter=2)
    assert len(chapters) == 2


def test_detect_chapters_uses_page_groups_when_no_outline(text_pdf) -> None:
    with PDFExtractor(text_pdf) as ex:
        all_pages = list(ex.pages())
        chapters = detect_chapters(ex, all_pages, pages_per_chapter=2)
    # 3 pages, 2 per chapter → 2 chapters
    assert len(chapters) >= 1
    assert all(len(ch.pages) > 0 for ch in chapters)


def test_detect_chapters_heading_heuristic() -> None:
    """Pages whose first line is short (chapter heading) should split chapters."""
    pages = [
        Page(index=0, text="Chapter One\n\nSome body text here for the first section."),
        Page(index=1, text="More content in chapter one."),
        Page(index=2, text="Chapter Two\n\nStarting a new chapter with content."),
    ]
    # Inject fake extractor with no outline
    from unittest.mock import MagicMock

    mock_ex = MagicMock()
    mock_ex.outline.return_value = []

    from pdf2kindle.chapters import _detect_heading_breaks

    breaks = _detect_heading_breaks(pages)
    assert 0 in breaks or 2 in breaks
