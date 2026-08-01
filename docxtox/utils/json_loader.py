"""Dynamic JSON/DOCX loader for utility tools."""

import json
import tempfile
import subprocess
from pathlib import Path
from typing import Optional
from docxtox.parser.models import Document


def load_document(input_file: str) -> Document:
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
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Handle schema-wrapped JSON from main.py
        if 'schema' in data:
            data = {k: v for k, v in data.items() if k != 'schema'}
        
        return Document(**data)
    
    # Handle DOCX input by calling main.py
    elif input_path.suffix.lower() == '.docx':
        # Create temporary directory for extraction
        with tempfile.TemporaryDirectory() as temp_dir:
            # Call main.py to extract and parse
            json_output = Path(temp_dir) / "temp_output.json"
            
            try:
                result = subprocess.run(
                    ['uv', 'run', 'python', 'docxtox-parse', str(input_path), '--json', str(json_output)],
                    capture_output=True,
                    text=True,
                    check=True
                )
            except subprocess.CalledProcessError as e:
                raise ValueError(f"Failed to parse DOCX: {e.stderr}")
            
            # Load the generated JSON
            if not json_output.exists():
                raise ValueError("JSON output was not generated")
            
            with open(json_output, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Handle schema-wrapped JSON
            if 'schema' in data:
                data = {k: v for k, v in data.items() if k != 'schema'}
            
            return Document(**data)
    
    else:
        raise ValueError(f"Unsupported file type: {input_path.suffix}. Expected .json or .docx")
