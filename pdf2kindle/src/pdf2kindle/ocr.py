from __future__ import annotations

import shutil

from PIL import Image

from .models import Page


def check_tesseract() -> None:
    """Raise RuntimeError if the tesseract binary is not on PATH."""
    if not shutil.which("tesseract"):
        raise RuntimeError(
            "Tesseract is not installed or not on PATH.\n"
            "Install it with:\n"
            "  Linux:  sudo apt-get install tesseract-ocr\n"
            "  macOS:  brew install tesseract\n"
            "  Windows: https://github.com/UB-Mannheim/tesseract/wiki"
        )


def needs_ocr(page: Page) -> bool:
    text = page.text.strip()
    return len(text) < 50


def ocr_page(img: Image.Image, lang: str = "eng") -> str:
    import pytesseract  # imported lazily so missing dep only errors when used

    return pytesseract.image_to_string(img, lang=lang)
