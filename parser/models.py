"""Pydantic data models for structured DOCX content."""

from pydantic import BaseModel, Field
from typing import Optional, List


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


class Paragraph(BaseModel):
    """Represents a paragraph with its runs and properties."""
    text: str = Field(default="", description="The full text content of the paragraph")
    runs: List[TextRun] = Field(default_factory=list, description="List of text runs in the paragraph")
    alignment: Optional[str] = Field(default=None, description="Paragraph alignment (left, center, right, justify)")
    style: Optional[str] = Field(default=None, description="Paragraph style reference")
    heading_level: Optional[int] = Field(default=None, description="Heading level if this is a heading (1-9)")
    hyperlinks: List[Hyperlink] = Field(default_factory=list, description="Hyperlinks in the paragraph")


class Document(BaseModel):
    """Represents the complete document structure."""
    schema: dict = Field(default_factory=lambda: {
        "version": "1.0",
        "description": "DOCX Parser Schema - Field definitions for LLM consumption",
        "fields": {
            "paragraph": {
                "text": "Full text content of the paragraph",
                "runs": "List of text runs with formatting",
                "alignment": "Paragraph alignment (left, center, right, justify)",
                "style": "Paragraph style reference",
                "heading_level": "Heading level (1-9) if applicable",
                "hyperlinks": "List of hyperlinks in the paragraph"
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
            "hyperlink": {
                "text": "Display text of the hyperlink",
                "target": "Target URL or relationship ID"
            }
        }
    }, description="Schema definition for LLM parsing")
    paragraphs: List[Paragraph] = Field(default_factory=list, description="List of paragraphs in the document")
    metadata: Optional[dict] = Field(default=None, description="Document metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "paragraphs": [
                    {
                        "text": "Hello World",
                        "runs": [{"text": "Hello World", "bold": False}],
                        "alignment": "left"
                    }
                ]
            }
        }
