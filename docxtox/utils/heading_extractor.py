"""Heading-based content extraction utilities."""

from typing import Optional, List, Dict
from pathlib import Path
from docxtox.parser.models import Document, Paragraph


def list_headings(document: Document) -> List[Dict]:
    """
    List all headings in the document with their levels and positions.
    
    Args:
        document: Parsed Document model
        
    Returns:
        List of heading dictionaries with text, level, and index
    """
    headings = []
    
    for idx, para in enumerate(document.paragraphs):
        # Check heading_level first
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
            headings.append({
                'index': len(headings) + 1,  # 1-based index for user selection
                'text': para.text,
                'level': heading_level,
                'paragraph_index': idx
            })
    
    return headings


def extract_heading_by_index(document: Document, heading_index: int, output_file: Optional[str] = None) -> str:
    """
    Extract content under a specific heading by its menu index.
    
    Args:
        document: Parsed Document model
        heading_index: 1-based index from the heading menu
        output_file: Optional path to write text file
        
    Returns:
        Text content under the specified heading
        
    Raises:
        IndexError: If heading_index is out of range
    """
    headings = list_headings(document)
    
    if heading_index < 1 or heading_index > len(headings):
        raise IndexError(f"Invalid heading index: {heading_index}. Valid range: 1-{len(headings)}")
    
    selected_heading = headings[heading_index - 1]
    para_index = selected_heading['paragraph_index']
    heading_level = selected_heading['level']
    
    content_parts = []
    
    # Start from the paragraph after the heading
    for i in range(para_index + 1, len(document.paragraphs)):
        para = document.paragraphs[i]
        
        # Detect heading level for this paragraph
        current_heading_level = para.heading_level
        if not current_heading_level and para.style:
            style_lower = para.style.lower()
            if 'heading' in style_lower or 'title' in style_lower:
                import re
                match = re.search(r'\d+', style_lower)
                if match:
                    current_heading_level = int(match.group())
                elif 'heading 1' in style_lower or 'title' in style_lower:
                    current_heading_level = 1
                elif 'heading 2' in style_lower:
                    current_heading_level = 2
                elif 'heading 3' in style_lower:
                    current_heading_level = 3
        
        # Stop at next heading of same or higher level
        if current_heading_level and current_heading_level <= heading_level:
            break
        
        if para.text.strip():
            content_parts.append(para.text)
    
    content = "\n\n".join(content_parts)
    
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    return content


def extract_all_headings(document: Document, output_file: Optional[str] = None) -> str:
    """
    Extract all headings from the document.
    
    Args:
        document: Parsed Document model
        output_file: Optional path to write text file
        
    Returns:
        All headings formatted with their levels
    """
    headings = list_headings(document)
    
    if not headings:
        result = "No headings found in document."
    else:
        lines = []
        for heading in headings:
            indent = "  " * (heading['level'] - 1)
            lines.append(f"{indent}H{heading['level']}: {heading['text']}")
        
        result = "\n".join(lines)
    
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(result)
    
    return result
