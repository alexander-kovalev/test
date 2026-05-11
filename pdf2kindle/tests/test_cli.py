from __future__ import annotations

import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


def test_cli_basic_conversion(text_pdf: Path, tmp_path: Path) -> None:
    out = tmp_path / "output.epub"
    result = subprocess.run(
        [sys.executable, "-m", "pdf2kindle", str(text_pdf), "-o", str(out), "--no-ocr"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert out.exists()
    assert zipfile.is_zipfile(out)


def test_cli_missing_input(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "pdf2kindle", str(tmp_path / "nonexistent.pdf"), "--no-ocr"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "not found" in result.stderr.lower()


def test_cli_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "pdf2kindle", "--version"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "pdf2kindle" in result.stdout


def test_cli_title_override(text_pdf: Path, tmp_path: Path) -> None:
    out = tmp_path / "output.epub"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pdf2kindle",
            str(text_pdf),
            "-o",
            str(out),
            "--title",
            "My Custom Title",
            "--no-ocr",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr

    # Check title in OPF
    with zipfile.ZipFile(out) as zf:
        opf_files = [n for n in zf.namelist() if n.endswith(".opf")]
        assert opf_files
        opf_content = zf.read(opf_files[0]).decode("utf-8")
    assert "My Custom Title" in opf_content


def test_cli_output_is_valid_epub(text_pdf: Path, tmp_path: Path) -> None:
    out = tmp_path / "output.epub"
    subprocess.run(
        [sys.executable, "-m", "pdf2kindle", str(text_pdf), "-o", str(out), "--no-ocr"],
        check=True,
        capture_output=True,
    )
    with zipfile.ZipFile(out) as zf:
        names = zf.namelist()
    assert "mimetype" in names
    assert any(n.endswith(".opf") for n in names)
    assert any("nav" in n for n in names)
