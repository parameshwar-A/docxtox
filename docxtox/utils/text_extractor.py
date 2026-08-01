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
    Extract content as Markdown with formatting preserved.
    
    Args:
        document: Parsed Document model
        output_file: Optional path to write markdown file
        
    Returns:
        Markdown string with headings, formatting, and structure
    """
    md_parts = []
    
    for para in document.paragraphs:
        if not para.text.strip():
            continue
        
        # Handle headings - check both heading_level and style
        heading_level = para.heading_level
        
        # If heading_level is not set, try to detect from style
        if not heading_level and para.style:
            style_lower = para.style.lower()
            if 'heading' in style_lower or 'title' in style_lower:
                # Extract heading level from style (e.g., "Heading1" -> 1)
                import re
                match = re.search(r'\d+', style_lower)
                if match:
                    heading_level = int(match.group())
                elif 'heading 1' in style_lower or 'title' in style_lower:
                    heading_level = 1
                elif 'heading 2' in style_lower:
                    heading_level = 2
                elif 'heading 3' in style_lower:
                    heading_level = 3
        
        if heading_level:
            heading_prefix = '#' * heading_level
            md_parts.append(f"{heading_prefix} {para.text}")
        else:
            # Handle text with formatting
            formatted_text = _apply_markdown_formatting(para.text, para.runs)
            md_parts.append(formatted_text)
    
    markdown = "\n\n".join(md_parts)
    
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown)
    
    return markdown


def _apply_markdown_formatting(text: str, runs) -> str:
    """Apply markdown formatting based on text runs."""
    if not runs or len(runs) <= 1:
        return text
    
    # Simple formatting - apply to entire paragraph if any run has formatting
    has_bold = any(run.bold for run in runs)
    has_italic = any(run.italic for run in runs)
    
    formatted = text
    if has_bold:
        formatted = f"**{formatted}**"
    if has_italic:
        formatted = f"*{formatted}*"
    
    return formatted
