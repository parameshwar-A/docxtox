import tempfile
from pathlib import Path
import pytest

from docxtox import (
    parse_docx,
    load_document,
    extract_text,
    extract_markdown,
    list_headings,
    extract_all_headings,
    extract_heading_by_index,
    list_tables,
    extract_table_by_index,
    extract_toc_text,
    extract_toc_markdown,
    list_headers_footers,
    extract_all_headers,
    extract_all_footers,
)


def test_load_document_from_docx(simple_text_docx):
    """Test load_document directly from a .docx file."""
    doc = load_document(simple_text_docx)
    assert len(doc.paragraphs) > 0


def test_extract_text(simple_text_docx):
    """Test extracting plain text from document."""
    doc = load_document(simple_text_docx)
    text = extract_text(doc)
    assert "simple line of text" in text


def test_extract_markdown(simple_text_docx):
    """Test extracting markdown from document."""
    doc = load_document(simple_text_docx)
    md = extract_markdown(doc)
    assert "simple line of text" in md


def test_headings_utils(headings_docx):
    """Test heading listing and extraction utilities."""
    doc = load_document(headings_docx)
    headings = list_headings(doc)
    assert isinstance(headings, list)
    assert len(headings) > 0

    all_headings = extract_all_headings(doc)
    assert len(all_headings) > 0


def test_table_utils(table_docx):
    """Test table listing and extraction."""
    with tempfile.TemporaryDirectory() as tmp_tables_dir:
        doc = parse_docx(table_docx, tables_output_dir=tmp_tables_dir)
        tables = list_tables(doc)
        assert isinstance(tables, list)
        assert len(tables) > 0

        table_html = extract_table_by_index(doc, table_index=1)
        assert "<table" in table_html.lower()


def test_toc_utils(toc_docx):
    """Test TOC extraction utilities."""
    doc = load_document(toc_docx)
    toc_text = extract_toc_text(doc)
    toc_md = extract_toc_markdown(doc)
    assert isinstance(toc_text, str)
    assert isinstance(toc_md, str)


def test_header_footer_utils(header_footer_docx):
    """Test header and footer extraction utilities."""
    doc = load_document(header_footer_docx)
    hf_dict = list_headers_footers(doc)
    assert "headers" in hf_dict
    assert "footers" in hf_dict

    headers = extract_all_headers(doc)
    footers = extract_all_footers(doc)
    assert isinstance(headers, str)
    assert isinstance(footers, str)
    assert "Headers (" in headers or "Footers (" in footers

