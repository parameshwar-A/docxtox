"""Configuration module for DOCX parser."""

from .constants import (
    NAMESPACES,
    SCHEMA_NAMESPACES,
    REQUIRED_FILES,
    REQUIRED_DIRECTORIES,
    OPTIONAL_FILES,
    ALIGNMENT_MAP,
    HEADING_STYLE_PATTERNS
)
from .extraction import (
    ExtractionMode,
    ExtractionConfig,
    EXTRACTION_PROFILES
)

__all__ = [
    'NAMESPACES',
    'SCHEMA_NAMESPACES',
    'REQUIRED_FILES',
    'REQUIRED_DIRECTORIES',
    'OPTIONAL_FILES',
    'ALIGNMENT_MAP',
    'HEADING_STYLE_PATTERNS',
    'ExtractionMode',
    'ExtractionConfig',
    'EXTRACTION_PROFILES'
]
