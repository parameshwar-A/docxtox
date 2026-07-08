"""Base strategy interface for content extraction."""

from abc import ABC, abstractmethod
from typing import Dict, Any
from xml.etree import ElementTree as ET


class ExtractionStrategy(ABC):
    """Abstract base class for extraction strategies."""
    
    @abstractmethod
    def extract(self, element: ET.Element, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract content from an XML element.
        
        Args:
            element: The XML element to extract from
            context: Additional context (relationships, styles, etc.)
        
        Returns:
            Dictionary containing extracted data
        """
        pass
