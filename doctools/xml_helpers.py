"""XML namespace constants and utilities for OOXML parsing."""

from xml.etree import ElementTree as ET
from typing import Optional, Any


# OOXML Namespace constants
NAMESPACES = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "ve": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "o": "urn:schemas-microsoft-com:office:office",
    "v": "urn:schemas-microsoft-com:vml",
    "w10": "urn:schemas-microsoft-com:office:word",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def get_namespace(tag: str) -> str:
    """Extract namespace URI from a tag."""
    if "}" in tag:
        return tag.split("}")[0].strip("{")
    return ""


def strip_namespace(tag: str) -> str:
    """Remove namespace from a tag to get local name."""
    if "}" in tag:
        return tag.split("}")[1]
    return tag


def find_element(
    element: ET.Element, tag: str, namespace: str = "w"
) -> Optional[ET.Element]:
    """Find a child element by tag with namespace support."""
    full_tag = f"{{{NAMESPACES[namespace]}}}{tag}"
    return element.find(full_tag)


def find_elements(element: ET.Element, tag: str, namespace: str = "w") -> list:
    """Find all child elements by tag with namespace support."""
    full_tag = f"{{{NAMESPACES[namespace]}}}{tag}"
    return element.findall(full_tag)


def get_element_text(
    element: ET.Element, tag: str, namespace: str = "w", default: str = ""
) -> str:
    """Get text content from a child element."""
    child = find_element(element, tag, namespace)
    if child is not None:
        return child.text or default
    return default


def get_element_attribute(
    element: ET.Element, attr: str, namespace: str = "w", default: Any = None
) -> Any:
    """Get attribute value from an element."""
    if namespace in NAMESPACES:
        full_attr = f"{{{NAMESPACES[namespace]}}}{attr}"
        return element.get(full_attr, default)
    return element.get(attr, default)


def register_namespaces():
    """Register all namespaces with ElementTree for pretty printing."""
    for prefix, uri in NAMESPACES.items():
        ET.register_namespace(prefix, uri)
