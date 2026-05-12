from __future__ import annotations

from .extractor import PDFExtractor, _OutlineEntry
from .models import Chapter, Page


def detect_chapters(
    extractor: PDFExtractor,
    all_pages: list[Page],
    *,
    pages_per_chapter: int = 20,
) -> list[Chapter]:
    outline = extractor.outline()
    if len(outline) >= 2:
        return _chapters_from_outline(outline, all_pages)

    heading_breaks = _detect_heading_breaks(all_pages)
    if len(heading_breaks) >= 3:
        return _chapters_from_breaks(heading_breaks, all_pages)

    return _chapters_from_page_groups(all_pages, pages_per_chapter)


def _chapters_from_outline(
    outline: list[_OutlineEntry], all_pages: list[Page]
) -> list[Chapter]:
    chapters: list[Chapter] = []
    for i, entry in enumerate(outline):
        start = entry.page_index
        end = outline[i + 1].page_index if i + 1 < len(outline) else len(all_pages)
        pages = all_pages[start:end]
        if pages:
            chapters.append(Chapter(title=entry.title, pages=pages))
    return chapters or [Chapter(title="Document", pages=all_pages)]


def _detect_heading_breaks(pages: list[Page]) -> list[int]:
    """Return page indices where a new chapter heading is detected.

    A heading is the first non-empty line of a page that:
    - has <= 8 words, AND
    - is followed immediately by a blank raw line (i.e. "Title\n\nbody...").
    """
    breaks: list[int] = []
    for page in pages:
        raw_lines = page.text.splitlines()
        # Find index of first non-empty line
        first_idx = next((i for i, l in enumerate(raw_lines) if l.strip()), None)
        if first_idx is None:
            continue
        first_line = raw_lines[first_idx].strip()
        word_count = len(first_line.split())
        # Blank line must follow the heading
        has_blank_after = (
            first_idx + 1 < len(raw_lines)
            and raw_lines[first_idx + 1].strip() == ""
        )
        if word_count <= 8 and has_blank_after:
            breaks.append(page.index)
    return breaks


def _chapters_from_breaks(breaks: list[int], all_pages: list[Page]) -> list[Chapter]:
    chapters: list[Chapter] = []
    break_set = set(breaks)
    current_pages: list[Page] = []
    current_title = "Introduction"

    for page in all_pages:
        if page.index in break_set and current_pages:
            chapters.append(Chapter(title=current_title, pages=current_pages))
            lines = [l.strip() for l in page.text.splitlines() if l.strip()]
            current_title = lines[0] if lines else f"Chapter {len(chapters) + 1}"
            current_pages = [page]
        else:
            if page.index in break_set:
                lines = [l.strip() for l in page.text.splitlines() if l.strip()]
                current_title = lines[0] if lines else f"Chapter {len(chapters) + 1}"
            current_pages.append(page)

    if current_pages:
        chapters.append(Chapter(title=current_title, pages=current_pages))

    return chapters or [Chapter(title="Document", pages=all_pages)]


def _chapters_from_page_groups(
    pages: list[Page], pages_per_chapter: int
) -> list[Chapter]:
    chapters: list[Chapter] = []
    for i in range(0, len(pages), pages_per_chapter):
        chunk = pages[i : i + pages_per_chapter]
        num = i // pages_per_chapter + 1
        chapters.append(Chapter(title=f"Chapter {num}", pages=chunk))
    return chapters or [Chapter(title="Document", pages=pages)]
