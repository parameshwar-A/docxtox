"""Custom exceptions for DOCX parsing."""


class DocxParseError(Exception):
    """Base exception for DOCX parsing errors."""
    pass


class InvalidStructureError(DocxParseError):
    """Raised when the DOCX structure is invalid or missing required components."""
    pass


class ExtractionError(DocxParseError):
    """Raised when content extraction fails."""
    pass


class ValidationError(DocxParseError):
    """Raised when validation of extracted data fails."""
    pass
