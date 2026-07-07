"""Core parser engine with Builder pattern for document construction."""

import os
import json
import xml.etree.ElementTree as ET
from typing import Dict, Any, Optional
from pathlib import Path

from .models import Document, Paragraph, TextRun, Hyperlink
from .exceptions import InvalidStructureError, ExtractionError
from doctools.xml_helpers import find_elements, find_element, strip_namespace, NAMESPACES
from doctools.registry import registry


class DocumentBuilder:
    """Builder pattern implementation for constructing document models."""
    
    def __init__(self, extraction_dir: str):
        """
        Initialize the document builder.
        
        Args:
            extraction_dir: Path to the extracted DOCX directory
        """
        self.extraction_dir = Path(extraction_dir)
        self.document_path = self.extraction_dir / "word" / "document.xml"
        self.rels_path = self.extraction_dir / "word" / "_rels" / "document.xml.rels"
        self.styles_path = self.extraction_dir / "word" / "styles.xml"
        
        self._validate_structure()
        
        # Register strategies
        self._register_strategies()
    
    def _validate_structure(self) -> None:
        """Validate that required files exist."""
        if not self.document_path.exists():
            raise InvalidStructureError(f"Document file not found: {self.document_path}")
        
        if not self.rels_path.exists():
            raise InvalidStructureError(f"Relationships file not found: {self.rels_path}")
    
    def _register_strategies(self) -> None:
        """Register extraction strategies with the registry."""
        # Import here to avoid circular dependency
        from extractors.text import TextExtractionStrategy
        # Register text extraction strategy for paragraphs
        registry.register('p', TextExtractionStrategy())
    
    def _parse_relationships(self) -> Dict[str, Dict[str, str]]:
        """
        Parse the relationships file.
        
        Returns:
            Dictionary mapping relationship IDs to relationship data
        """
        rels_manifest = {}
        
        try:
            tree = ET.parse(self.rels_path)
            root = tree.getroot()
            
            for rel in root:
                r_id = rel.get('Id')
                r_type = rel.get('Type')
                target = rel.get('Target')
                
                if r_id:
                    rels_manifest[r_id] = {
                        'Type': r_type,
                        'Target': target
                    }
        except Exception as e:
            raise ExtractionError(f"Failed to parse relationships: {e}")
        
        return rels_manifest
    
    def _parse_styles(self) -> Dict[str, Any]:
        """
        Parse the styles file if it exists.
        
        Returns:
            Dictionary of style definitions
        """
        styles_manifest = {}
        
        if not self.styles_path.exists():
            return styles_manifest
        
        try:
            tree = ET.parse(self.styles_path)
            root = tree.getroot()
            
            for style in find_elements(root, 'style'):
                style_id = style.get('styleId')
                if style_id:
                    styles_manifest[style_id] = {
                        'type': style.get('type'),
                        'name': style.get('name')
                    }
        except Exception as e:
            # Styles are optional, don't fail if parsing fails
            print(f"Warning: Failed to parse styles: {e}")
        
        return styles_manifest
    
    def build(self) -> Document:
        """
        Build the document model from the extracted DOCX.
        
        Returns:
            Document model with extracted content
        """
        # Parse supporting files
        rels_manifest = self._parse_relationships()
        styles_manifest = self._parse_styles()
        
        # Build context for strategies
        context = {
            'rels_manifest': rels_manifest,
            'styles_manifest': styles_manifest,
            'extraction_dir': str(self.extraction_dir)
        }
        
        # Parse document.xml
        paragraphs = []
        
        try:
            tree = ET.parse(str(self.document_path))
            root = tree.getroot()
            
            # Find body element first
            body = find_element(root, 'body')
            if body is None:
                raise InvalidStructureError("No body element found in document.xml")
            
            # Find all paragraph elements within body
            for element in find_elements(body, 'p'):
                tag = strip_namespace(element.tag)
                
                # Route to registered strategy
                if registry.has_strategy(tag):
                    strategy = registry.get(tag)
                    extracted_data = strategy.extract(element, context)
                    
                    # Convert to Paragraph model
                    paragraph = self._create_paragraph_model(extracted_data)
                    paragraphs.append(paragraph)
        except Exception as e:
            raise ExtractionError(f"Failed to parse document: {e}")
        
        # Create document model
        document = Document(paragraphs=paragraphs)
        
        return document
    
    def _create_paragraph_model(self, data: Dict[str, Any]) -> Paragraph:
        """
        Create a Paragraph model from extracted data.
        
        Args:
            data: Dictionary of extracted paragraph data
        
        Returns:
            Paragraph model instance
        """
        # Convert runs to TextRun models
        runs = []
        for run_data in data.get('runs', []):
            run = TextRun(
                text=run_data.get('text', ''),
                bold=run_data.get('bold', False),
                italic=run_data.get('italic', False),
                underline=run_data.get('underline', False),
                font_name=run_data.get('font_name'),
                font_size=run_data.get('font_size'),
                color=run_data.get('color')
            )
            runs.append(run)
        
        # Convert hyperlinks to Hyperlink models
        hyperlinks = []
        for hl_data in data.get('hyperlinks', []):
            hyperlink = Hyperlink(
                text=hl_data.get('text', ''),
                target=hl_data.get('target')
            )
            hyperlinks.append(hyperlink)
        
        # Create paragraph
        paragraph = Paragraph(
            text=data.get('text', ''),
            runs=runs,
            alignment=data.get('alignment'),
            style=data.get('style'),
            heading_level=data.get('heading_level'),
            hyperlinks=hyperlinks
        )
        
        return paragraph
    
    def to_json(self, document: Document, output_path: Optional[str] = None, indent: int = 2) -> str:
        """
        Convert document to JSON string.
        
        Args:
            document: Document model to convert
            output_path: Optional path to write JSON file
            indent: JSON indentation level
        
        Returns:
            JSON string representation
        """
        json_str = document.model_dump_json(indent=indent)
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(json_str)
        
        return json_str


def parse_docx(extraction_dir: str, output_json: Optional[str] = None) -> Document:
    """
    Convenience function to parse a DOCX from an extracted directory.
    
    Args:
        extraction_dir: Path to the extracted DOCX directory
        output_json: Optional path to write JSON output
    
    Returns:
        Document model
    """
    builder = DocumentBuilder(extraction_dir)
    document = builder.build()
    
    if output_json:
        builder.to_json(document, output_json)
    
    return document
