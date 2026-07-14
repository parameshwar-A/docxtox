"""Concrete component implementations for DOCX parsing using Composite pattern."""

from typing import Dict, Any
from xml.etree import ElementTree as ET
from doctools.xml_helpers import find_elements, find_element, strip_namespace, get_element_attribute
from config import ExtractionConfig
from .composite import CompositeComponent, LeafComponent


class DocumentComponent(CompositeComponent):
    """Root document component."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse document element."""
        self.data = {
            'type': 'document',
            'namespace': element.tag
        }
        
        # Find and parse body
        body = find_element(element, 'body')
        if body is not None:
            from .components import BodyComponent
            body_component = BodyComponent(self.config)
            body_component.parse(body, context)
            self.add_child(body_component)


class BodyComponent(CompositeComponent):
    """Body container component."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse body element and its children."""
        self.data = {
            'type': 'body',
        }
        
        # Parse all child elements (paragraphs, tables, etc.)
        for child in element:
            tag = strip_namespace(child.tag)
            
            if not self.should_parse(tag):
                continue
            
            # Route to appropriate component based on tag
            if tag == 'p':
                from .components import ParagraphComponent
                component = ParagraphComponent(self.config)
            elif tag == 'tbl':
                from .components import TableComponent
                component = TableComponent(self.config)
            else:
                # Skip unknown elements for now
                continue
            
            component.parse(child, context)
            self.add_child(component)


class ParagraphComponent(CompositeComponent):
    """Paragraph component containing runs and properties."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse paragraph element."""
        # Extract paragraph properties
        p_pr = find_element(element, 'pPr')
        alignment = None
        style = None
        
        if p_pr is not None:
            jc = find_element(p_pr, 'jc')
            if jc is not None:
                val = get_element_attribute(jc, 'val')
                from config.constants import ALIGNMENT_MAP
                alignment = ALIGNMENT_MAP.get(val, val)
            
            p_style = find_element(p_pr, 'pStyle')
            if p_style is not None:
                style = get_element_attribute(p_style, 'val')
        
        self.data = {
            'type': 'paragraph',
            'alignment': alignment,
            'style': style,
        }
        
        # Parse runs
        for child in element:
            tag = strip_namespace(child.tag)
            
            if not self.should_parse(tag):
                continue
            
            if tag == 'r':
                from .components import RunComponent
                component = RunComponent(self.config)
                component.parse(child, context)
                self.add_child(component)
            elif tag == 'hyperlink':
                from .components import HyperlinkComponent
                component = HyperlinkComponent(self.config)
                component.parse(child, context)
                self.add_child(component)


class RunComponent(CompositeComponent):
    """Run component containing text and formatting."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse run element."""
        # Extract run properties
        r_pr = find_element(element, 'rPr')
        bold = False
        italic = False
        underline = False
        strike = False
        highlight = None
        font_name = None
        font_size = None
        color = None
        
        # Always extract formatting from XML, apply config filtering later
        if r_pr is not None:
            bold = find_element(r_pr, 'b') is not None
            italic = find_element(r_pr, 'i') is not None
            underline = find_element(r_pr, 'u') is not None
            strike = find_element(r_pr, 'strike') is not None
            
            # Extract highlight color
            highlight_elem = find_element(r_pr, 'highlight')
            if highlight_elem is not None:
                highlight = get_element_attribute(highlight_elem, 'val')
            
            r_fonts = find_element(r_pr, 'rFonts')
            if r_fonts is not None:
                font_name = get_element_attribute(r_fonts, 'ascii') or get_element_attribute(r_fonts, 'hAnsi')
            
            sz = find_element(r_pr, 'sz')
            if sz is not None:
                size_val = get_element_attribute(sz, 'val')
                if size_val:
                    try:
                        font_size = float(size_val) / 2.0
                    except ValueError:
                        pass
            
            color_elem = find_element(r_pr, 'color')
            if color_elem is not None:
                color = get_element_attribute(color_elem, 'val')
        
        # Apply config filtering - if config says don't include formatting, set to None
        if self.config and not self.config.include_formatting:
            bold = None
            italic = None
            underline = None
            strike = None
            highlight = None
            font_name = None
            font_size = None
            color = None
        
        self.data = {
            'type': 'run',
            'bold': bold,
            'italic': italic,
            'underline': underline,
            'strike': strike,
            'highlight': highlight,
            'font_name': font_name,
            'font_size': font_size,
            'color': color,
        }
        
        # Parse text
        t_elem = find_element(element, 't')
        if t_elem is not None:
            from .components import TextComponent
            component = TextComponent(self.config)
            component.parse(t_elem, context)
            self.add_child(component)


class TextComponent(LeafComponent):
    """Leaf component for text content."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse text element."""
        self.data = {
            'type': 'text',
            'content': element.text or ''
        }


class HyperlinkComponent(CompositeComponent):
    """Hyperlink component."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse hyperlink element."""
        rels_manifest = context.get('rels_manifest', {})
        r_id = get_element_attribute(element, 'id', namespace='r')
        target = None
        
        if r_id and r_id in rels_manifest:
            target = rels_manifest[r_id].get('Target')
        
        self.data = {
            'type': 'hyperlink',
            'target': target if self.config and self.config.include_hyperlinks else None,
        }
        
        # Parse runs within hyperlink
        for child in element:
            tag = strip_namespace(child.tag)
            if tag == 'r':
                from .components import RunComponent
                component = RunComponent(self.config)
                component.parse(child, context)
                self.add_child(component)


class TableComponent(CompositeComponent):
    """Table component for table extraction."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse table element."""
        self.data = {
            'type': 'table',
        }
        
        # Parse rows
        for child in element:
            tag = strip_namespace(child.tag)
            if tag == 'tr':
                from .components import TableRowComponent
                component = TableRowComponent(self.config)
                component.parse(child, context)
                self.add_child(component)


class TableRowComponent(CompositeComponent):
    """Table row component."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse table row element."""
        self.data = {
            'type': 'table_row',
        }
        
        # Parse cells
        for child in element:
            tag = strip_namespace(child.tag)
            if tag == 'tc':
                from .components import TableCellComponent
                component = TableCellComponent(self.config)
                component.parse(child, context)
                self.add_child(component)


class TableCellComponent(CompositeComponent):
    """Table cell component."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse table cell element."""
        self.data = {
            'type': 'table_cell',
        }
        
        # Parse paragraphs within cell
        for child in element:
            tag = strip_namespace(child.tag)
            if tag == 'p':
                from .components import ParagraphComponent
                component = ParagraphComponent(self.config)
                component.parse(child, context)
                self.add_child(component)
