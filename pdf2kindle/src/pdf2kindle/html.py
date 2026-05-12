from __future__ import annotations

import html as _html

from .models import Chapter, EmbeddedImage

_XHTML_TEMPLATE = """\
<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="{lang}">
<head>
  <meta charset="utf-8"/>
  <title>{title}</title>
  <style>
    body {{ font-family: serif; line-height: 1.5; margin: 1em 1em; }}
    p {{ margin: 0.5em 0; text-indent: 1.5em; }}
    h1 {{ font-size: 1.4em; text-align: center; margin: 1em 0; text-indent: 0; }}
    img {{ max-width: 100%; height: auto; display: block; margin: 1em auto; }}
  </style>
</head>
<body>
{body}
</body>
</html>"""


def chapter_to_xhtml(
    chapter: Chapter,
    image_srcs: dict[tuple[int, int], str],
    lang: str = "en",
) -> str:
    """Render a Chapter as an XHTML string.

    image_srcs maps (page_index, image_index) -> relative EPUB src path.
    """
    parts: list[str] = [f"<h1>{_html.escape(chapter.title)}</h1>"]

    for page in chapter.pages:
        paragraphs = _split_paragraphs(page.text)
        for para in paragraphs:
            parts.append(f"<p>{_html.escape(para)}</p>")

        for img_idx, _img in enumerate(page.images):
            src = image_srcs.get((page.index, img_idx))
            if src:
                parts.append(f'<img src="{src}" alt=""/>')

    body = "\n".join(parts)
    return _XHTML_TEMPLATE.format(
        lang=lang, title=_html.escape(chapter.title), body=body
    )


def _split_paragraphs(text: str) -> list[str]:
    """Split raw extracted text into paragraph strings."""
    blocks = text.split("\n\n")
    result = []
    for block in blocks:
        cleaned = " ".join(block.split())
        if cleaned:
            result.append(cleaned)
    return result
