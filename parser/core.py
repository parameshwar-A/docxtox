"""Core parser engine using Composite pattern for document construction."""

import xml.etree.ElementTree as ET
from typing import Dict, Any, Optional
from pathlib import Path

from .models import Document, Paragraph, TextRun, Hyperlink
from .exceptions import InvalidStructureError, ExtractionError
from doctools.xml_helpers import find_element
from config import ExtractionConfig, ExtractionMode
from .components import DocumentComponent


class DocumentBuilder:
    """Builder using Composite pattern for document construction."""

    def __init__(self, extraction_dir: str, config: Optional[ExtractionConfig] = None):
        """
        Initialize the document builder.

        Args:
            extraction_dir: Path to the extracted DOCX directory
            config: Extraction configuration (defaults to full extraction)
        """
        self.extraction_dir = Path(extraction_dir)
        self.document_path = self.extraction_dir / "word" / "document.xml"
        self.rels_path = self.extraction_dir / "word" / "_rels" / "document.xml.rels"
        self.styles_path = self.extraction_dir / "word" / "styles.xml"
        self.config = config or ExtractionConfig(mode=ExtractionMode.FULL)

        self._validate_structure()

    def _validate_structure(self) -> None:
        """Validate that required files exist."""
        if not self.document_path.exists():
            raise InvalidStructureError(
                f"Document file not found: {self.document_path}"
            )

        if not self.rels_path.exists():
            raise InvalidStructureError(
                f"Relationships file not found: {self.rels_path}"
            )

    def _parse_relationships(self) -> Dict[str, Dict[str, str]]:
        """Parse the relationships file."""
        rels_manifest = {}

        try:
            tree = ET.parse(str(self.rels_path))
            root = tree.getroot()

            for rel in root:
                r_id = rel.get("Id")
                r_type = rel.get("Type")
                target = rel.get("Target")

                if r_id:
                    rels_manifest[r_id] = {"Type": r_type, "Target": target}
        except Exception as e:
            raise ExtractionError(f"Failed to parse relationships: {e}")

        return rels_manifest

    def _parse_styles(self) -> Dict[str, Any]:
        """Parse the styles file if it exists."""
        styles_manifest = {}

        if not self.styles_path.exists():
            return styles_manifest

        try:
            tree = ET.parse(str(self.styles_path))
            root = tree.getroot()

            from doctools.xml_helpers import find_elements
            for style in find_elements(root, "style"):
                style_id = style.get("styleId")
                if style_id:
                    styles_manifest[style_id] = {
                        "type": style.get("type"),
                        "name": style.get("name"),
                    }
        except Exception as e:
            print(f"Warning: Failed to parse styles: {e}")

        return styles_manifest

    def build(self) -> Document:
        """
        Build the document model using Composite pattern.

        Returns:
            Document model with extracted content
        """
        # Parse supporting files
        rels_manifest = self._parse_relationships()
        styles_manifest = self._parse_styles()

        # Build context for components
        context = {
            "rels_manifest": rels_manifest,
            "styles_manifest": styles_manifest,
            "extraction_dir": str(self.extraction_dir),
            "config": self.config,
        }

        # Parse document using Composite pattern
        try:
            tree = ET.parse(str(self.document_path))
            root = tree.getroot()

            # Create root document component
            document_component = DocumentComponent(self.config)
            document_component.parse(root, context)

            # Convert composite tree to Pydantic models
            document = self._composite_to_document(document_component)

            return document

        except Exception as e:
            raise ExtractionError(f"Failed to parse document: {e}")

    def _composite_to_document(self, document_component: DocumentComponent) -> Document:
        """
        Convert composite component tree to Pydantic Document model.

        Args:
            document_component: Root document component

        Returns:
            Document model
        """
        paragraphs = []
        body_component = None

        # Find body component
        for child in document_component.get_children():
            if child.data.get("type") == "body":
                body_component = child
                break

        if body_component is None:
            return Document(paragraphs=[])

        # Process paragraphs from body
        for child in body_component.get_children():
            if child.data.get("type") == "paragraph":
                paragraph = self._component_to_paragraph(child)
                paragraphs.append(paragraph)

        return Document(paragraphs=paragraphs)

    def _component_to_paragraph(self, paragraph_component) -> Paragraph:
        """Convert paragraph component to Paragraph model."""
        runs = []
        hyperlinks = []
        full_text = []

        for child in paragraph_component.get_children():
            if child.data.get("type") == "run":
                run = self._component_to_run(child)
                runs.append(run)
                if run.text:
                    full_text.append(run.text)
            elif child.data.get("type") == "hyperlink":
                hyperlink = self._component_to_hyperlink(child)
                hyperlinks.append(hyperlink)
                if hyperlink.text:
                    full_text.append(hyperlink.text)

        return Paragraph(
            text="".join(full_text),
            runs=runs,
            alignment=paragraph_component.data.get("alignment"),
            style=paragraph_component.data.get("style"),
            heading_level=None,  # TODO: extract from style
            hyperlinks=hyperlinks,
        )

    def _component_to_run(self, run_component) -> TextRun:
        """Convert run component to TextRun model."""
        text = ""
        for child in run_component.get_children():
            if child.data.get("type") == "text":
                text = child.data.get("content", "")
                break

        return TextRun(
            text=text,
            bold=run_component.data.get("bold") or False,
            italic=run_component.data.get("italic") or False,
            underline=run_component.data.get("underline") or False,
            strike=run_component.data.get("strike") or False,
            highlight=run_component.data.get("highlight"),
            font_name=run_component.data.get("font_name"),
            font_size=run_component.data.get("font_size"),
            color=run_component.data.get("color"),
        )

    def _component_to_hyperlink(self, hyperlink_component) -> Hyperlink:
        """Convert hyperlink component to Hyperlink model."""
        text = ""
        for child in hyperlink_component.get_children():
            if child.data.get("type") == "run":
                run = self._component_to_run(child)
                text = run.text
                break

        return Hyperlink(text=text, target=hyperlink_component.data.get("target"))

    def _remove_false_values(self, data: Any) -> Any:
        """
        Remove False values from nested dict/list structures for LLM token efficiency.
        Keeps True values and removes False, None, and empty values.
        
        Args:
            data: Data to clean (dict, list, or primitive)
        
        Returns:
            Cleaned data with False values removed
        """
        if isinstance(data, dict):
            return {
                k: self._remove_false_values(v)
                for k, v in data.items()
                if v is not None and v is not False and v != [] and v != ""
            }
        elif isinstance(data, list):
            return [
                self._remove_false_values(item)
                for item in data
                if item is not None and item is not False
            ]
        else:
            return data

    def to_json(self, document: Document, output_path: Optional[str] = None, indent: int = 2) -> str:
        """
        Convert document to JSON string, optimized for LLM token efficiency.
        Excludes None, False, and empty values to reduce token count.
        Includes schema definition at top level for LLM parsing.

        Args:
            document: Document model to convert
            output_path: Optional path to write JSON file
            indent: JSON indentation level

        Returns:
            JSON string representation
        """
        import json
        
        # Dump to dict with None values excluded
        data_dict = document.model_dump(exclude_none=True)
        
        # Remove False values for LLM efficiency (but keep schema intact)
        cleaned_data = self._remove_false_values(data_dict)
        
        # Ensure schema is always present and at the top
        if 'schema' not in cleaned_data or not cleaned_data['schema']:
            cleaned_data['schema'] = document.schema
        
        # Reorder to put schema first
        schema = cleaned_data.pop('schema')
        final_data = {'schema': schema, **cleaned_data}
        
        # Convert to JSON
        json_str = json.dumps(final_data, indent=indent, ensure_ascii=False)

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)

        return json_str


def parse_docx(
    extraction_dir: str,
    output_json: Optional[str] = None,
    config: Optional[ExtractionConfig] = None
) -> Document:
    """
    Convenience function to parse a DOCX using Composite pattern.

    Args:
        extraction_dir: Path to the extracted DOCX directory
        output_json: Optional path to write JSON output
        config: Extraction configuration (defaults to full extraction)

    Returns:
        Document model
    """
    builder = DocumentBuilder(extraction_dir, config)
    document = builder.build()

    if output_json:
        builder.to_json(document, output_json)

    return document
