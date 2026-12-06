"""Utility tools for simple DOCX content extraction."""

from .json_loader import load_document
from .text_extractor import extract_text, extract_markdown
from .markdown_converter import MarkdownConverter, convert_to_markdown
from .heading_extractor import list_headings, extract_heading_by_index, extract_all_headings
from .toc_extractor import extract_toc_text, extract_toc_markdown
from .table_extractor import list_tables, extract_table_by_index
from .header_footer_extractor import list_headers_footers, extract_header_footer_by_index, extract_all_headers_footers, extract_all_headers, extract_all_footers

__all__ = [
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
    'extract_all_footers'
]
