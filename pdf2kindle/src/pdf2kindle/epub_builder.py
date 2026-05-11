from __future__ import annotations

import io
import uuid
from pathlib import Path

from ebooklib import epub
from PIL import Image as PILImage

from .html import chapter_to_xhtml
from .models import Chapter, Metadata


def build_epub(
    chapters: list[Chapter],
    metadata: Metadata,
    cover_image: PILImage.Image | None,
    out_path: Path,
) -> None:
    book = epub.EpubBook()
    book.set_identifier(str(uuid.uuid4()))
    book.set_title(metadata.title)
    book.set_language(metadata.language)
    book.add_author(metadata.author)

    # Cover
    if cover_image is not None:
        cover_bytes = _pil_to_jpeg_bytes(cover_image)
        book.set_cover("cover.jpg", cover_bytes)

    # Collect all images and assign EPUB paths
    image_srcs: dict[tuple[int, int], str] = {}
    epub_images: list[epub.EpubImage] = []

    for chapter in chapters:
        for page in chapter.pages:
            for img_idx, emb_img in enumerate(page.images):
                item_name = f"images/p{page.index}_i{img_idx}.{emb_img.ext}"
                image_srcs[(page.index, img_idx)] = f"../{item_name}"
                epub_item = epub.EpubImage(
                    uid=f"img_{page.index}_{img_idx}",
                    file_name=item_name,
                    media_type="image/jpeg" if emb_img.ext == "jpg" else "image/png",
                    content=emb_img.data,
                )
                epub_images.append(epub_item)
                book.add_item(epub_item)

    # Chapters
    epub_chapters: list[epub.EpubHtml] = []
    for ch_idx, chapter in enumerate(chapters):
        xhtml = chapter_to_xhtml(chapter, image_srcs, lang=metadata.language)
        item = epub.EpubHtml(
            uid=f"chapter_{ch_idx}",
            file_name=f"chapter_{ch_idx:04d}.xhtml",
            title=chapter.title,
            lang=metadata.language,
        )
        item.set_content(xhtml.encode("utf-8"))
        book.add_item(item)
        epub_chapters.append(item)

    # Navigation
    book.toc = tuple(
        epub.Link(ch.file_name, ch.title, f"toc_{i}")
        for i, ch in enumerate(epub_chapters)
    )
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = ["nav", *epub_chapters]

    epub.write_epub(str(out_path), book)


def _pil_to_jpeg_bytes(img: PILImage.Image) -> bytes:
    buf = io.BytesIO()
    rgb = img.convert("RGB")
    rgb.save(buf, format="JPEG", quality=85)
    return buf.getvalue()
