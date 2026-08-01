"""Header and footer extraction utilities."""

from typing import Dict, List, Optional


def list_headers_footers(document) -> Dict[str, List[Dict]]:
    """
    List all headers and footers in the document.
    
    Args:
        document: Document object with headers and footers
        
    Returns:
        Dictionary with 'headers' and 'footers' keys, each containing a list of header/footer info
    """
    result = {
        'headers': [],
        'footers': []
    }
    
    for i, header in enumerate(document.headers, 1):
        header_info = {
            'index': i,
            'type': header.type,
            'subtype': header.subtype or 'default',
            'rel_id': header.rel_id,
            'paragraphs_count': len(header.paragraphs),
            'fields_count': len(header.fields),
            'page_number_position': header.page_number_position
        }
        result['headers'].append(header_info)
    
    for i, footer in enumerate(document.footers, 1):
        footer_info = {
            'index': i,
            'type': footer.type,
            'subtype': footer.subtype or 'default',
            'rel_id': footer.rel_id,
            'paragraphs_count': len(footer.paragraphs),
            'fields_count': len(footer.fields),
            'page_number_position': footer.page_number_position
        }
        result['footers'].append(footer_info)
    
    return result


def extract_header_footer_by_index(document, hf_type: str, index: int, output_file: Optional[str] = None) -> str:
    """
    Extract a specific header or footer by index.
    
    Args:
        document: Document object with headers and footers
        hf_type: 'header' or 'footer'
        index: 1-based index of the header/footer to extract
        output_file: Optional file path to write output
        
    Returns:
        Formatted text representation of the header/footer
    """
    if hf_type == 'header':
        items = document.headers
        type_name = 'Header'
    else:
        items = document.footers
        type_name = 'Footer'
    
    if index < 1 or index > len(items):
        raise IndexError(f"Invalid {hf_type} index. Valid range: 1-{len(items)}")
    
    item = items[index - 1]
    
    # Build formatted output
    lines = []
    lines.append(f"{type_name} {index}")
    lines.append(f"  Type: {item.type}")
    lines.append(f"  Subtype: {item.subtype or 'default'}")
    lines.append(f"  Relationship ID: {item.rel_id}")
    
    if item.page_number_position:
        lines.append(f"  Page Number Position: {item.page_number_position}")
    
    if item.paragraphs:
        lines.append(f"  Paragraphs ({len(item.paragraphs)}):")
        for para in item.paragraphs:
            if para.text.strip():
                lines.append(f"    - {para.text.strip()}")
    
    if item.fields:
        lines.append(f"  Fields ({len(item.fields)}):")
        for field in item.fields:
            field_info = f"    - Type: {field.field_type or 'Unknown'}"
            if field.instruction:
                field_info += f", Instruction: {field.instruction}"
            if field.format:
                field_info += f", Format: {field.format}"
            lines.append(field_info)
    
    result = '\n'.join(lines)
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
    
    return result


def extract_all_headers_footers(document, output_file: Optional[str] = None) -> str:
    """
    Extract all headers and footers from the document.
    
    Args:
        document: Document object with headers and footers
        output_file: Optional file path to write output
        
    Returns:
        Formatted text representation of all headers and footers
    """
    lines = []
    
    if document.headers:
        lines.append(f"Headers ({len(document.headers)}):")
        lines.append("=" * 50)
        for i, header in enumerate(document.headers, 1):
            lines.append(f"\nHeader {i}:")
            lines.append(f"  Type: {header.type}")
            lines.append(f"  Subtype: {header.subtype or 'default'}")
            lines.append(f"  Relationship ID: {header.rel_id}")
            
            if header.page_number_position:
                lines.append(f"  Page Number Position: {header.page_number_position}")
            
            if header.paragraphs:
                lines.append(f"  Paragraphs ({len(header.paragraphs)}):")
                for para in header.paragraphs:
                    if para.text.strip():
                        lines.append(f"    - {para.text.strip()}")
            
            if header.fields:
                lines.append(f"  Fields ({len(header.fields)}):")
                for field in header.fields:
                    field_info = f"    - Type: {field.field_type or 'Unknown'}"
                    if field.instruction:
                        field_info += f", Instruction: {field.instruction}"
                    if field.format:
                        field_info += f", Format: {field.format}"
                    lines.append(field_info)
    
    if document.footers:
        lines.append(f"\nFooters ({len(document.footers)}):")
        lines.append("=" * 50)
        for i, footer in enumerate(document.footers, 1):
            lines.append(f"\nFooter {i}:")
            lines.append(f"  Type: {footer.type}")
            lines.append(f"  Subtype: {footer.subtype or 'default'}")
            lines.append(f"  Relationship ID: {footer.rel_id}")
            
            if footer.page_number_position:
                lines.append(f"  Page Number Position: {footer.page_number_position}")
            
            if footer.paragraphs:
                lines.append(f"  Paragraphs ({len(footer.paragraphs)}):")
                for para in footer.paragraphs:
                    if para.text.strip():
                        lines.append(f"    - {para.text.strip()}")
            
            if footer.fields:
                lines.append(f"  Fields ({len(footer.fields)}):")
                for field in footer.fields:
                    field_info = f"    - Type: {field.field_type or 'Unknown'}"
                    if field.instruction:
                        field_info += f", Instruction: {field.instruction}"
                    if field.format:
                        field_info += f", Format: {field.format}"
                    lines.append(field_info)
    
    if not document.headers and not document.footers:
        lines.append("No headers or footers found in document.")
    
    result = '\n'.join(lines)
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
    
    return result


def extract_all_headers(document, output_file: Optional[str] = None) -> str:
    """
    Extract all headers from the document.
    
    Args:
        document: Document object with headers
        output_file: Optional file path to write output
        
    Returns:
        Formatted text representation of all headers
    """
    lines = []
    
    if document.headers:
        lines.append(f"Headers ({len(document.headers)}):")
        lines.append("=" * 50)
        for i, header in enumerate(document.headers, 1):
            lines.append(f"\nHeader {i}:")
            lines.append(f"  Type: {header.type}")
            lines.append(f"  Subtype: {header.subtype or 'default'}")
            lines.append(f"  Relationship ID: {header.rel_id}")
            
            if header.page_number_position:
                lines.append(f"  Page Number Position: {header.page_number_position}")
            
            if header.paragraphs:
                lines.append(f"  Paragraphs ({len(header.paragraphs)}):")
                for para in header.paragraphs:
                    if para.text.strip():
                        lines.append(f"    - {para.text.strip()}")
            
            if header.fields:
                lines.append(f"  Fields ({len(header.fields)}):")
                for field in header.fields:
                    field_info = f"    - Type: {field.field_type or 'Unknown'}"
                    if field.instruction:
                        field_info += f", Instruction: {field.instruction}"
                    if field.format:
                        field_info += f", Format: {field.format}"
                    lines.append(field_info)
    else:
        lines.append("No headers found in document.")
    
    result = '\n'.join(lines)
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
    
    return result


def extract_all_footers(document, output_file: Optional[str] = None) -> str:
    """
    Extract all footers from the document.
    
    Args:
        document: Document object with footers
        output_file: Optional file path to write output
        
    Returns:
        Formatted text representation of all footers
    """
    lines = []
    
    if document.footers:
        lines.append(f"Footers ({len(document.footers)}):")
        lines.append("=" * 50)
        for i, footer in enumerate(document.footers, 1):
            lines.append(f"\nFooter {i}:")
            lines.append(f"  Type: {footer.type}")
            lines.append(f"  Subtype: {footer.subtype or 'default'}")
            lines.append(f"  Relationship ID: {footer.rel_id}")
            
            if footer.page_number_position:
                lines.append(f"  Page Number Position: {footer.page_number_position}")
            
            if footer.paragraphs:
                lines.append(f"  Paragraphs ({len(footer.paragraphs)}):")
                for para in footer.paragraphs:
                    if para.text.strip():
                        lines.append(f"    - {para.text.strip()}")
            
            if footer.fields:
                lines.append(f"  Fields ({len(footer.fields)}):")
                for field in footer.fields:
                    field_info = f"    - Type: {field.field_type or 'Unknown'}"
                    if field.instruction:
                        field_info += f", Instruction: {field.instruction}"
                    if field.format:
                        field_info += f", Format: {field.format}"
                    lines.append(field_info)
    else:
        lines.append("No footers found in document.")
    
    result = '\n'.join(lines)
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
    
    return result
