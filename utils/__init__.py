"""Utility tools for simple DOCX content extraction."""

from .json_loader import load_document
from .text_extractor import extract_text, extract_markdown
from .heading_extractor import list_headings, extract_heading_by_index
from .toc_extractor import extract_toc_text, extract_toc_markdown
from .table_extractor import list_tables, extract_table_by_index

__all__ = [
    'load_document',
    'extract_text',
    'extract_markdown',
    'list_headings',
    'extract_heading_by_index',
    'extract_toc_text',
    'extract_toc_markdown',
    'list_tables',
    'extract_table_by_index'
]
