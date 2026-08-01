"""Core parser module for DOCX parsing."""

from .core import DocumentBuilder, parse_docx
from .models import Document, Paragraph, TextRun, Hyperlink
from .exceptions import DocxParseError, InvalidStructureError, ExtractionError

__all__ = [
    'DocumentBuilder',
    'parse_docx',
    'Document',
    'Paragraph',
    'TextRun',
    'Hyperlink',
    'DocxParseError',
    'InvalidStructureError',
    'ExtractionError'
]
