"""Dynamic JSON/DOCX loader for utility tools."""

import json
from pathlib import Path
from typing import Optional, Union
from docxtox.parser.models import Document
from docxtox.parser.core import parse_docx
from docxtox.parser.exceptions import DocxParseError


def load_document(
    input_file: Union[str, Path],
    images_output_dir: Optional[str] = None,
) -> Document:
    """
    Load document from either JSON or DOCX file.
    
    Args:
        input_file: Path to .json or .docx file
        
    Returns:
        Document model
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file type is unsupported or JSON is invalid
    """
    input_path = Path(input_file)
    
    if not input_path.exists():
        raise FileNotFoundError(f"File not found: {input_file}")
    
    # Handle JSON input directly
    if input_path.suffix.lower() == '.json':
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Handle schema-wrapped JSON from CLI/builder
            if 'schema' in data:
                data = {k: v for k, v in data.items() if k != 'schema'}
            
            return Document(**data)
        except Exception as e:
            raise ValueError(f"Invalid JSON document: {e}") from e
    
    # Handle DOCX input by directly invoking parse_docx
    elif input_path.suffix.lower() == '.docx':
        try:
            return parse_docx(input_path, images_output_dir=images_output_dir)
        except DocxParseError as e:
            raise ValueError(f"Failed to parse DOCX: {e}") from e
        except Exception as e:
            raise ValueError(f"Failed to parse DOCX: {e}") from e
    
    else:
        raise ValueError(f"Unsupported file type: {input_path.suffix}. Expected .json or .docx")

