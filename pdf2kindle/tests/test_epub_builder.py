from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from pdf2kindle.epub_builder import build_epub
from pdf2kindle.models import Chapter, Metadata, Page


def _simple_chapters() -> list[Chapter]:
    return [
        Chapter(
            title="Chapter One",
            pages=[Page(index=0, text="Hello world.\n\nThis is a test paragraph.")],
        ),
        Chapter(
            title="Chapter Two",
            pages=[Page(index=1, text="Second chapter content here.")],
        ),
    ]


def test_build_epub_creates_valid_zip(tmp_path: Path) -> None:
    out = tmp_path / "out.epub"
    meta = Metadata(title="Test Book", author="Test Author", language="en", page_count=2)
    build_epub(_simple_chapters(), meta, cover_image=None, out_path=out)

    assert out.exists()
    assert zipfile.is_zipfile(out)


def test_build_epub_contains_opf(tmp_path: Path) -> None:
    out = tmp_path / "out.epub"
    meta = Metadata(title="Test Book", author="Test Author", language="en", page_count=2)
    build_epub(_simple_chapters(), meta, cover_image=None, out_path=out)

    with zipfile.ZipFile(out) as zf:
        names = zf.namelist()
    opf_files = [n for n in names if n.endswith(".opf")]
    assert opf_files, "No .opf file found in EPUB"


def test_build_epub_contains_chapter_html(tmp_path: Path) -> None:
    out = tmp_path / "out.epub"
    meta = Metadata(title="Test Book", author="Test Author", language="en", page_count=2)
    build_epub(_simple_chapters(), meta, cover_image=None, out_path=out)

    with zipfile.ZipFile(out) as zf:
        names = zf.namelist()
        xhtml_files = [n for n in names if n.endswith(".xhtml")]
        assert len(xhtml_files) >= 2  # nav + at least 1 chapter

        # Check chapter content
        chapter_files = [n for n in xhtml_files if "chapter_" in n]
        assert chapter_files
        content = zf.read(chapter_files[0]).decode("utf-8")
        assert "Chapter One" in content
        assert "Hello world" in content


def test_build_epub_with_cover(tmp_path: Path) -> None:
    from PIL import Image

    out = tmp_path / "out.epub"
    meta = Metadata(title="Cover Test", author="Author", language="en", page_count=1)
    cover = Image.new("RGB", (100, 150), color="blue")
    build_epub(_simple_chapters(), meta, cover_image=cover, out_path=out)

    with zipfile.ZipFile(out) as zf:
        names = zf.namelist()
    assert any("cover" in n.lower() for n in names)


def test_build_epub_nav_document(tmp_path: Path) -> None:
    out = tmp_path / "out.epub"
    meta = Metadata(title="Nav Test", author="Author", language="en", page_count=2)
    build_epub(_simple_chapters(), meta, cover_image=None, out_path=out)

    with zipfile.ZipFile(out) as zf:
        names = zf.namelist()
        nav_files = [n for n in names if "nav" in n.lower() and n.endswith(".xhtml")]
        assert nav_files
