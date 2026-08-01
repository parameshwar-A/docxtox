"""Table of Contents extraction utilities."""

from typing import Optional, List
from pathlib import Path
from docxtox.parser.models import Document, TOCItem


def extract_toc_text(document: Document, output_file: Optional[str] = None) -> str:
    """
    Extract Table of Contents as plain text.
    
    Args:
        document: Parsed Document model
        output_file: Optional path to write TOC as text file
        
    Returns:
        Plain text string of TOC
    """
    toc_items = document.toc if document.toc else []
    text_parts = []
    
    for item in toc_items:
        indent = "  " * (item.level - 1)
        text_parts.append(f"{indent}- {item.text}")
        if item.target_bookmark:
            text_parts.append(f"{indent}  (Bookmark: {item.target_bookmark})")
    
    text = "\n".join(text_parts)
    
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
    
    return text


def extract_toc_markdown(document: Document, output_file: Optional[str] = None) -> str:
    """
    Extract Table of Contents as Markdown format.
    
    Args:
        document: Parsed Document model
        output_file: Optional path to write TOC as markdown file
        
    Returns:
        Markdown string of TOC
    """
    toc_items = document.toc if document.toc else []
    md_parts = []
    
    md_parts.append("# Table of Contents\n")
    
    for item in toc_items:
        indent = "  " * (item.level - 1)
        md_parts.append(f"{indent}- {item.text}")
        if item.target_bookmark:
            md_parts.append(f"{indent}  `[{item.target_bookmark}]`")
    
    markdown = "\n".join(md_parts)
    
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown)
    
    return markdown
