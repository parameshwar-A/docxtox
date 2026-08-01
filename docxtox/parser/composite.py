"""Composite pattern implementation for DOCX document parsing."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from xml.etree import ElementTree as ET
from docxtox.config import ExtractionConfig


class Component(ABC):
    """Base component interface for the Composite pattern."""
    
    def __init__(self, element: Optional[ET.Element] = None, config: Optional[ExtractionConfig] = None):
        """
        Initialize component.
        
        Args:
            element: XML element to parse
            config: Extraction configuration
        """
        self.element = element
        self.config = config
        self.children: List['Component'] = []
        self.data: Dict[str, Any] = {}
    
    @abstractmethod
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """
        Parse the XML element and populate component data.
        
        Args:
            element: XML element to parse
            context: Parsing context (relationships, styles, config)
        """
        pass
    
    @abstractmethod
    def add_child(self, child: 'Component') -> None:
        """Add a child component."""
        pass
    
    @abstractmethod
    def remove_child(self, child: 'Component') -> None:
        """Remove a child component."""
        pass
    
    @abstractmethod
    def get_children(self) -> List['Component']:
        """Get child components."""
        pass
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert component to dictionary representation.
        
        Returns:
            Dictionary with component data and children
        """
        result = self.data.copy()
        result['children'] = [child.to_dict() for child in self.children]
        return result
    
    def should_parse(self, element_tag: str) -> bool:
        """
        Check if element should be parsed based on configuration.
        
        Args:
            element_tag: XML tag to check
        
        Returns:
            True if element should be parsed
        """
        if self.config is None:
            return True
        return self.config.should_extract_element(element_tag)


class LeafComponent(Component):
    """Leaf component that has no children (e.g., Text)."""
    
    def add_child(self, child: Component) -> None:
        """Leaf components cannot have children."""
        raise NotImplementedError("Leaf components cannot have children")
    
    def remove_child(self, child: Component) -> None:
        """Leaf components cannot have children."""
        raise NotImplementedError("Leaf components cannot have children")
    
    def get_children(self) -> List[Component]:
        """Leaf components have no children."""
        return []


class CompositeComponent(Component):
    """Composite component that can have children (e.g., Paragraph, Run)."""
    
    def add_child(self, child: Component) -> None:
        """Add a child component."""
        self.children.append(child)
    
    def remove_child(self, child: Component) -> None:
        """Remove a child component."""
        if child in self.children:
            self.children.remove(child)
    
    def get_children(self) -> List[Component]:
        """Get child components."""
        return self.children.copy()
