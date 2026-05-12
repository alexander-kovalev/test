from __future__ import annotations

from pathlib import Path

from .chapters import detect_chapters
from .epub_builder import build_epub
from .extractor import PDFExtractor
from .models import ConvertOptions, Metadata
from .ocr import check_tesseract, needs_ocr, ocr_page


def convert(
    pdf_path: Path,
    out_path: Path,
    opts: ConvertOptions,
    title_override: str = "",
    author_override: str = "",
    language_override: str = "",
) -> Path:
    if opts.ocr:
        check_tesseract()

    with PDFExtractor(pdf_path, password=opts.password) as ex:
        meta = ex.metadata()
        if title_override:
            meta.title = title_override
        if author_override:
            meta.author = author_override
        if language_override:
            meta.language = language_override

        # Extract all pages, applying OCR where needed
        all_pages = []
        for page in ex.pages():
            if opts.ocr and needs_ocr(page):
                img = ex.render_page(page.index, dpi=300)
                page.text = ocr_page(img, lang=opts.ocr_lang)
            all_pages.append(page)

        chapters = detect_chapters(
            ex, all_pages, pages_per_chapter=opts.pages_per_chapter
        )

        # Cover: render first page at 150 DPI
        cover_image = None
        if len(ex) > 0:
            try:
                cover_image = ex.render_page(0, dpi=150)
            except Exception:
                pass

        build_epub(chapters, meta, cover_image, out_path)

    return out_path
