"""Text extraction utilities for simple content export."""

from typing import Optional
from pathlib import Path
from docxtox.parser.models import Document


def extract_text(document: Document, output_file: Optional[str] = None) -> str:
    """
    Extract plain text from document paragraphs.
    
    Args:
        document: Parsed Document model
        output_file: Optional path to write text file
        
    Returns:
        Plain text string with paragraph separation
    """
    text_parts = []
    
    for para in document.paragraphs:
        if para.text.strip():  # Skip empty paragraphs
            text_parts.append(para.text)
    
    text = "\n\n".join(text_parts)
    
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
    
    return text


def extract_markdown(document: Document, output_file: Optional[str] = None) -> str:
    """
    Extract content as Markdown with formatting and inline HTML tables preserved.

    Args:
        document: Parsed Document model
        output_file: Optional path to write markdown file

    Returns:
        Markdown string with headings, formatting, tables, and structure
    """
    from docxtox.utils.markdown_converter import convert_to_markdown

    return convert_to_markdown(document, output_file=output_file)
