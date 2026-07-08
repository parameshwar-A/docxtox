"""Centralized constants for DOCX parsing."""

# OOXML Namespace constants
NAMESPACES = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'pic': 'http://schemas.openxmlformats.org/drawingml/2006/picture',
    've': 'http://schemas.openxmlformats.org/markup-compatibility/2006',
    'o': 'urn:schemas-microsoft-com:office:office',
    'v': 'urn:schemas-microsoft-com:',
    'w10': 'urn:schemas-microsoft-com:office:word',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
}

# Additional XML schema namespaces for validation
SCHEMA_NAMESPACES = {
    'content_types': 'http://schemas.openxmlformats.org/package/2006/content-types',
    'package_rels': 'http://schemas.openxmlformats.org/package/2006/relationships',
    'office_document': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument',
}

# DOCX structure paths
REQUIRED_FILES = [
    '[Content_Types].xml',
    '_rels/.rels',
    'word/document.xml',
]

REQUIRED_DIRECTORIES = [
    '_rels',
    'word',
]

OPTIONAL_FILES = [
    'docProps/app.xml',
    'docProps/core.xml',
    'word/_rels/document.xml.rels',
    'word/styles.xml',
]

# Paragraph alignment mapping from OOXML values to readable names
ALIGNMENT_MAP = {
    'left': 'left',
    'center': 'center',
    'right': 'right',
    'both': 'justify',
    'distribute': 'justify',
    'start': 'left',
    'end': 'right',
}

# Heading style patterns for detecting heading levels
HEADING_STYLE_PATTERNS = [
    ('Heading', int),  # Heading1, Heading2, etc.
    ('heading', int),  # heading1, heading2, etc.
    ('Head', int),     # Head1, Head2, etc.
]
