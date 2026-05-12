from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .convert import convert
from .models import ConvertOptions


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pdf2kindle",
        description="Convert a PDF file to a Kindle-compatible EPUB.",
    )
    parser.add_argument("input", metavar="INPUT.pdf", help="Path to the input PDF file")
    parser.add_argument(
        "-o", "--output", metavar="OUTPUT.epub", help="Path for the output EPUB file"
    )
    parser.add_argument("--title", default="", help="Override the book title")
    parser.add_argument("--author", default="", help="Override the book author")
    parser.add_argument(
        "--language", default="", help="Language code (default: en)"
    )
    parser.add_argument(
        "--ocr",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Use OCR for pages with no text layer (requires Tesseract). Default: on.",
    )
    parser.add_argument(
        "--ocr-lang",
        default="eng",
        metavar="LANG",
        help="Tesseract language code(s), e.g. 'eng', 'chi_sim+eng' (default: eng)",
    )
    parser.add_argument(
        "--pages-per-chapter",
        type=int,
        default=20,
        metavar="N",
        help="Fallback: group N pages into each chapter when no outline is found (default: 20)",
    )
    parser.add_argument(
        "--password",
        default="",
        metavar="PASS",
        help="Password for encrypted PDFs",
    )
    parser.add_argument("--version", action="version", version=f"pdf2kindle {__version__}")

    args = parser.parse_args(argv)

    pdf_path = Path(args.input)
    if not pdf_path.exists():
        print(f"Error: input file not found: {pdf_path}", file=sys.stderr)
        return 1
    if pdf_path.suffix.lower() != ".pdf":
        print(f"Warning: input file does not have a .pdf extension: {pdf_path}", file=sys.stderr)

    out_path = Path(args.output) if args.output else pdf_path.with_suffix(".epub")

    if out_path.exists():
        print(f"Warning: output file already exists and will be overwritten: {out_path}", file=sys.stderr)

    opts = ConvertOptions(
        ocr=args.ocr,
        ocr_lang=args.ocr_lang,
        pages_per_chapter=args.pages_per_chapter,
        password=args.password,
    )

    try:
        result = convert(
            pdf_path,
            out_path,
            opts,
            title_override=args.title,
            author_override=args.author,
            language_override=args.language,
        )
        print(f"Converted: {result}")
        return 0
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1
