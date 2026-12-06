"""
Docxtox - A powerful DOCX parser and extraction tool.

This package provides functionality for parsing DOCX files into structured JSON,
as well as utilities for common extraction tasks.
"""

__version__ = "0.2.0"

# Main parser exports
from docxtox.parser.core import parse_docx
from docxtox.parser.exceptions import DocxParseError
from docxtox.config.extraction import ExtractionConfig, ExtractionMode, EXTRACTION_PROFILES

# Utility exports
from docxtox.utils.json_loader import load_document
from docxtox.utils.text_extractor import extract_text, extract_markdown
from docxtox.utils.markdown_converter import MarkdownConverter, convert_to_markdown
from docxtox.utils.heading_extractor import list_headings, extract_heading_by_index, extract_all_headings
from docxtox.utils.toc_extractor import extract_toc_text, extract_toc_markdown
from docxtox.utils.table_extractor import list_tables, extract_table_by_index
from docxtox.utils.header_footer_extractor import (
    list_headers_footers,
    extract_header_footer_by_index,
    extract_all_headers_footers,
    extract_all_headers,
    extract_all_footers
)

__all__ = [
    # Parser
    'parse_docx',
    'DocxParseError',
    # Config
    'ExtractionConfig',
    'ExtractionMode',
    'EXTRACTION_PROFILES',
    # Utils
    'load_document',
    'extract_text',
    'extract_markdown',
    'MarkdownConverter',
    'convert_to_markdown',
    'list_headings',
    'extract_heading_by_index',
    'extract_all_headings',
    'extract_toc_text',
    'extract_toc_markdown',
    'list_tables',
    'extract_table_by_index',
    'list_headers_footers',
    'extract_header_footer_by_index',
    'extract_all_headers_footers',
    'extract_all_headers',
    'extract_all_footers',
]
