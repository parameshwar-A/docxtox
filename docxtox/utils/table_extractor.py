"""Table extraction utilities."""

from typing import Optional, List, Dict
from pathlib import Path
import shutil
from docxtox.parser.models import Document, Table


def list_tables(document: Document) -> List[Dict]:
    """
    List all tables in the document with their metadata.
    
    Args:
        document: Parsed Document model
        
    Returns:
        List of table dictionaries with metadata
    """
    tables = []
    
    for idx, table in enumerate(document.tables):
        tables.append({
            'index': idx + 1,  # 1-based index for user selection
            'table_number': table.table_number,
            'rows_count': table.rows_count,
            'columns_count': table.columns_count,
            'style': table.style,
            'html_path': table.html_path
        })
    
    return tables


def extract_table_by_index(document: Document, table_index: int, output_file: Optional[str] = None) -> str:
    """
    Extract table HTML by its menu index.
    
    Args:
        document: Parsed Document model
        table_index: 1-based index from the table menu
        output_file: Optional path to copy table HTML file
        
    Returns:
        HTML content of the table
        
    Raises:
        IndexError: If table_index is out of range
        FileNotFoundError: If table HTML file doesn't exist
    """
    tables = list_tables(document)
    
    if table_index < 1 or table_index > len(tables):
        raise IndexError(f"Invalid table index: {table_index}. Valid range: 1-{len(tables)}")
    
    selected_table = tables[table_index - 1]
    html_path = selected_table['html_path']
    
    if not html_path:
        raise FileNotFoundError("Table HTML path is not available")
    
    html_source_path = Path(html_path)
    
    if not html_source_path.exists():
        raise FileNotFoundError(f"Table HTML file not found: {html_path}")
    
    # Read HTML content
    with open(html_source_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Copy to output file if specified
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(html_source_path, output_path)
    
    return html_content
