import json
import tempfile
from pathlib import Path
import pytest

from docxtox import parse_docx, ExtractionConfig, ExtractionMode, EXTRACTION_PROFILES
from docxtox.parser.models import Document
from docxtox.parser.exceptions import DocxParseError


def test_parse_docx_direct_file(simple_text_docx):
    """Test parsing a .docx file directly."""
    doc = parse_docx(simple_text_docx)
    assert isinstance(doc, Document)
    assert len(doc.paragraphs) > 0
    assert any("simple line of text" in p.text for p in doc.paragraphs)


def test_parse_docx_to_json_file(simple_text_docx):
    """Test parsing a .docx file and writing to JSON output."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp_file:
        output_json = tmp_file.name

    try:
        doc = parse_docx(simple_text_docx, output_json=output_json)
        assert isinstance(doc, Document)
        assert Path(output_json).exists()

        with open(output_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "paragraphs" in data
        assert "schema" in data or "metadata" in data
    finally:
        Path(output_json).unlink(missing_ok=True)


def test_parse_docx_modes(headings_docx):
    """Test parsing with different extraction modes."""
    config = ExtractionConfig(mode=ExtractionMode.TEXT_ONLY)
    doc = parse_docx(headings_docx, config=config)
    assert isinstance(doc, Document)
    assert len(doc.paragraphs) > 0


def test_parse_docx_profiles(headings_docx):
    """Test parsing with predefined profiles."""
    minimal_config = EXTRACTION_PROFILES["minimal"]
    doc = parse_docx(headings_docx, config=minimal_config)
    assert isinstance(doc, Document)
    assert len(doc.paragraphs) > 0


def test_parse_nonexistent_file():
    """Test parsing non-existent file raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        parse_docx("non_existent_file_xyz_123.docx")
