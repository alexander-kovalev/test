"""Generate fixture PDFs at test session start using reportlab."""
from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _make_text_pdf(path: Path) -> None:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(path), pagesize=letter)
    # Page 1 - acts as chapter 1
    c.setFont("Helvetica-Bold", 18)
    c.drawString(72, 700, "Chapter One")
    c.setFont("Helvetica", 12)
    c.drawString(72, 660, "This is the first chapter of our document.")
    c.drawString(72, 640, "It contains some sample text for testing purposes.")
    c.showPage()

    # Page 2
    c.setFont("Helvetica", 12)
    c.drawString(72, 700, "Continuing Chapter One with more text content here.")
    c.drawString(72, 680, "Lorem ipsum dolor sit amet consectetur adipiscing elit.")
    c.showPage()

    # Page 3 - new chapter
    c.setFont("Helvetica-Bold", 18)
    c.drawString(72, 700, "Chapter Two")
    c.setFont("Helvetica", 12)
    c.drawString(72, 660, "This is the second chapter of our document.")
    c.showPage()

    c.save()


def _make_scanned_pdf(path: Path) -> None:
    """A PDF with no text layer — each page is a rasterized image."""
    from io import BytesIO

    from PIL import Image, ImageDraw, ImageFont
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(path), pagesize=letter)
    for page_num in range(2):
        # Create a white image with text drawn on it
        img = Image.new("RGB", (612, 792), color="white")
        draw = ImageDraw.Draw(img)
        draw.text((72, 100), f"Scanned page {page_num + 1}", fill="black")
        draw.text((72, 130), "This text has no PDF text layer.", fill="black")

        img_buf = BytesIO()
        img.save(img_buf, format="PNG")
        img_buf.seek(0)

        # Save image to temp file and embed in PDF
        tmp_img = path.parent / f"_tmp_scan_{page_num}.png"
        img.save(str(tmp_img))
        c.drawImage(str(tmp_img), 0, 0, width=612, height=792)
        c.showPage()

    c.save()

    # Clean up temp images
    for f in path.parent.glob("_tmp_scan_*.png"):
        f.unlink()


def _make_mixed_pdf(path: Path) -> None:
    """Page 1 has text layer; page 2 is a rasterized image."""
    from io import BytesIO

    from PIL import Image, ImageDraw
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(path), pagesize=letter)

    # Page 1 — text layer
    c.setFont("Helvetica", 12)
    c.drawString(72, 700, "This page has a proper text layer.")
    c.drawString(72, 680, "It should be extracted without OCR.")
    c.showPage()

    # Page 2 — rasterized image
    img = Image.new("RGB", (612, 792), color="white")
    draw = ImageDraw.Draw(img)
    draw.text((72, 100), "This page is scanned — no text layer.", fill="black")
    tmp_img = path.parent / "_tmp_mixed.png"
    img.save(str(tmp_img))
    c.drawImage(str(tmp_img), 0, 0, width=612, height=792)
    c.showPage()

    c.save()
    tmp_img.unlink(missing_ok=True)


@pytest.fixture(scope="session", autouse=True)
def generate_fixtures() -> None:
    FIXTURES_DIR.mkdir(exist_ok=True)
    _make_text_pdf(FIXTURES_DIR / "hello_text.pdf")
    _make_scanned_pdf(FIXTURES_DIR / "scanned.pdf")
    _make_mixed_pdf(FIXTURES_DIR / "mixed.pdf")


@pytest.fixture(scope="session")
def text_pdf() -> Path:
    return FIXTURES_DIR / "hello_text.pdf"


@pytest.fixture(scope="session")
def scanned_pdf() -> Path:
    return FIXTURES_DIR / "scanned.pdf"


@pytest.fixture(scope="session")
def mixed_pdf() -> Path:
    return FIXTURES_DIR / "mixed.pdf"
