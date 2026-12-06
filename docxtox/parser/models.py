"""Pydantic data models for structured DOCX content."""

from pydantic import BaseModel, Field
from typing import Optional, List, Tuple


class Bookmark(BaseModel):
    """Represents a bookmark in the document."""
    id: str = Field(description="Bookmark ID")
    name: str = Field(description="Bookmark name")


class BreakItem(BaseModel):
    """Represents a document break (page, column, section)."""
    break_type: str = Field(description="The type of break: 'page', 'column', or section break types like 'nextPage', 'evenPage', etc.")


class TOCItem(BaseModel):
    """Represents an item in the Table of Contents."""
    text: str = Field(description="The display text of the TOC item")
    level: int = Field(description="The indentation level (e.g., 1 for TOC1)")
    target_bookmark: Optional[str] = Field(default=None, description="The internal bookmark this item links to")


class TextRun(BaseModel):
    """Represents a text run with formatting properties."""
    text: str = Field(default="", description="The text content of the run")
    bold: bool = Field(default=False, description="Whether the text is bold")
    italic: bool = Field(default=False, description="Whether the text is italic")
    underline: bool = Field(default=False, description="Whether the text is underlined")
    strike: bool = Field(default=False, description="Whether the text has strikethrough")
    highlight: Optional[str] = Field(default=None, description="Highlight color name or hex")
    font_name: Optional[str] = Field(default=None, description="Font family name")
    font_size: Optional[float] = Field(default=None, description="Font size in points")
    color: Optional[str] = Field(default=None, description="Font color as hex string")
    style: Optional[str] = Field(default=None, description="Style reference")


class Hyperlink(BaseModel):
    """Represents a hyperlink within a paragraph."""
    text: str = Field(description="The display text of the hyperlink")
    target: Optional[str] = Field(default=None, description="The target URL or relationship ID")
    anchor: Optional[str] = Field(default=None, description="The internal bookmark anchor")


class Table(BaseModel):
    """Represents a table in the document with HTML file reference."""
    table_number: int = Field(description="Sequential table number in document")
    html_path: str = Field(description="Path to extracted HTML file for the table")
    html_content: Optional[str] = Field(default=None, exclude=True, description="In-memory HTML content of the table (excluded from JSON)")
    rows_count: int = Field(description="Number of rows in the table")
    columns_count: int = Field(description="Number of columns in the table")
    style: Optional[str] = Field(default=None, description="Table style name")


class Image(BaseModel):
    """Represents an image embedded in the document."""
    rel_id: str = Field(description="Relationship ID for the image")
    original_path: str = Field(description="Original path in the DOCX structure")
    extracted_path: Optional[str] = Field(default=None, description="Path to extracted image file")
    width: Optional[int] = Field(default=None, description="Image width in EMU units")
    height: Optional[int] = Field(default=None, description="Image height in EMU units")
    alt_text: Optional[str] = Field(default=None, description="Alternative text for the image")
    wrap_mode: Optional[str] = Field(default=None, description="Wrap mode for the image (e.g. inline, wrapSquare, wrapTight)")


class Paragraph(BaseModel):
    """Represents a paragraph with its runs and properties."""
    text: str = Field(default="", description="The full text content of the paragraph")
    runs: List[TextRun] = Field(default_factory=list, description="List of text runs in the paragraph")
    default_run_formatting: Optional[dict] = Field(default=None, description="Common formatting applied to runs in this paragraph to save tokens")
    images: List[Image] = Field(default_factory=list, description="Images embedded in the paragraph")
    alignment: Optional[str] = Field(default=None, description="Paragraph alignment (left, center, right, justify)")
    style: Optional[str] = Field(default=None, description="Paragraph style reference")
    heading_level: Optional[int] = Field(default=None, description="Heading level if this is a heading (1-9)")
    hyperlinks: List[Hyperlink] = Field(default_factory=list, description="Hyperlinks in the paragraph")
    bookmarks: List[Bookmark] = Field(default_factory=list, description="Bookmarks within this paragraph")
    breaks: List[BreakItem] = Field(default_factory=list, description="Page or section breaks associated with this paragraph")


class FieldInstruction(BaseModel):
    """Represents a field instruction (e.g., page number, date)."""
    field_type: Optional[str] = Field(default=None, description="Type of field (e.g., 'PAGE', 'DATE', 'PAGEREF')")
    instruction: Optional[str] = Field(default=None, description="Field instruction text")
    value: Optional[str] = Field(default=None, description="Computed field value")
    format: Optional[str] = Field(default=None, description="Field format (e.g., 'MERGEFORMAT')")


class HeaderFooter(BaseModel):
    """Represents a header or footer in the document."""
    type: str = Field(description="Type: 'header' or 'footer'")
    subtype: Optional[str] = Field(default=None, description="Subtype: 'default', 'first', or 'even'")
    rel_id: str = Field(description="Relationship ID for this header/footer")
    paragraphs: List[Paragraph] = Field(default_factory=list, description="Paragraphs in the header/footer")
    fields: List[FieldInstruction] = Field(default_factory=list, description="Field instructions (page numbers, etc.)")
    page_number_position: Optional[str] = Field(default=None, description="Page number position if present (e.g., 'top', 'bottom')")


class Document(BaseModel):
    """Represents the complete document structure."""
    doc_schema: Optional[dict] = Field(default_factory=lambda: {
        "version": "1.0",
        "description": "DOCX Parser Schema - Field definitions for LLM consumption",
        "fields": {
            "paragraph": {
                "text": "Full text content of the paragraph",
                "runs": "List of text runs with formatting",
                "default_run_formatting": "Common formatting applied to runs (runs inherit these unless overridden)",
                "images": "List of images embedded in the paragraph",
                "alignment": "Paragraph alignment (left, center, right, justify)",
                "style": "Paragraph style reference",
                "heading_level": "Heading level (1-9) if applicable",
                "hyperlinks": "List of hyperlinks in the paragraph",
                "bookmarks": "List of bookmarks within this paragraph",
                "breaks": "List of page or section breaks associated with this paragraph"
            },
            "run": {
                "text": "Text content of the run",
                "bold": "Whether text is bold",
                "italic": "Whether text is italic",
                "underline": "Whether text is underlined",
                "strike": "Whether text has strikethrough",
                "highlight": "Highlight color name or hex",
                "font_name": "Font family name",
                "font_size": "Font size in points",
                "color": "Font color as hex string",
                "style": "Style reference"
            },
            "image": {
                "rel_id": "Relationship ID for the image",
                "original_path": "Original path in the DOCX structure",
                "extracted_path": "Path to extracted image file",
                "width": "Image width in EMU units",
                "height": "Image height in EMU units",
                "alt_text": "Alternative text for the image",
                "wrap_mode": "Wrap mode for the image"
            },
            "hyperlink": {
                "text": "Display text of the hyperlink",
                "target": "Target URL or relationship ID",
                "anchor": "Internal bookmark anchor"
            },
            "bookmark": {
                "id": "Bookmark ID",
                "name": "Bookmark name"
            },
            "break_item": {
                "break_type": "The type of break: 'page', 'column', 'nextPage', 'evenPage', etc."
            },
            "toc_item": {
                "text": "Display text of the TOC entry",
                "level": "Indentation level (e.g., 1 for TOC1)",
                "target_bookmark": "Target bookmark name"
            },
            "table": {
                "table_number": "Sequential table number in document",
                "html_path": "Path to extracted HTML file for the table",
                "rows_count": "Number of rows in the table",
                "columns_count": "Number of columns in the table",
                "style": "Table style name"
            },
            "field_instruction": {
                "field_type": "Type of field (e.g., 'PAGE', 'DATE', 'PAGEREF')",
                "instruction": "Field instruction text",
                "value": "Computed field value",
                "format": "Field format (e.g., 'MERGEFORMAT')"
            },
            "header_footer": {
                "type": "Type: 'header' or 'footer'",
                "subtype": "Subtype: 'default', 'first', or 'even'",
                "rel_id": "Relationship ID for this header/footer",
                "paragraphs": "Paragraphs in the header/footer",
                "fields": "Field instructions (page numbers, etc.)",
                "page_number_position": "Page number position if present (e.g., 'top', 'bottom')"
            }
        }
    }, description="Schema definition for LLM parsing")
    paragraphs: List[Paragraph] = Field(default_factory=list, description="List of paragraphs in the document")
    tables: List[Table] = Field(default_factory=list, description="List of tables in the document")
    body_order: List[Tuple[str, int]] = Field(default_factory=list, exclude=True, description="Original document order of paragraphs and tables (excluded from JSON)")
    toc: List[TOCItem] = Field(default_factory=list, description="Table of contents items")
    headers: List[HeaderFooter] = Field(default_factory=list, description="Document headers")
    footers: List[HeaderFooter] = Field(default_factory=list, description="Document footers")
    metadata: Optional[dict] = Field(default=None, description="Document metadata")
