"""Text extraction strategy for DOCX paragraphs."""

from typing import Dict, Any, List
from xml.etree import ElementTree as ET
from . import ExtractionStrategy
from doctools.xml_helpers import (
    find_element, find_elements, get_element_text, 
    get_element_attribute, strip_namespace
)
from parser.models import TextRun, Hyperlink


class TextExtractionStrategy(ExtractionStrategy):
    """Strategy for extracting text content from paragraphs."""
    
    def extract(self, element: ET.Element, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract text content from a paragraph element.
        
        Args:
            element: The <w:p> element
            context: Dictionary containing relationships, styles, etc.
        
        Returns:
            Dictionary with paragraph data including text, runs, formatting
        """
        rels_manifest = context.get('rels_manifest', {})
        styles_manifest = context.get('styles_manifest', {})
        
        # Extract paragraph properties
        alignment = self._extract_alignment(element)
        style = self._extract_paragraph_style(element)
        heading_level = self._extract_heading_level(style, styles_manifest)
        
        # Extract runs
        runs = []
        full_text = []
        run_elements = find_elements(element, 'r')
        
        for run_elem in run_elements:
            run_data = self._parse_run_element(run_elem)
            runs.append(run_data)
            if run_data['text']:
                full_text.append(run_data['text'])
        
        # Extract hyperlinks
        hyperlinks = self._extract_hyperlinks(element, rels_manifest)
        
        return {
            'text': ''.join(full_text),
            'runs': runs,
            'alignment': alignment,
            'style': style,
            'heading_level': heading_level,
            'hyperlinks': hyperlinks
        }
    
    def _extract_alignment(self, element: ET.Element) -> str:
        """Extract paragraph alignment."""
        p_pr = find_element(element, 'pPr')
        if p_pr is None:
            return None
        
        jc = find_element(p_pr, 'jc')
        if jc is not None:
            val = get_element_attribute(jc, 'val')
            alignment_map = {
                'left': 'left',
                'center': 'center',
                'right': 'right',
                'both': 'justify',
                'distribute': 'justify'
            }
            return alignment_map.get(val, val)
        return None
    
    def _extract_paragraph_style(self, element: ET.Element) -> str:
        """Extract paragraph style reference."""
        p_pr = find_element(element, 'pPr')
        if p_pr is None:
            return None
        
        p_style = find_element(p_pr, 'pStyle')
        if p_style is not None:
            return get_element_attribute(p_style, 'val')
        return None
    
    def _extract_heading_level(self, style: str, styles_manifest: Dict) -> int:
        """Determine heading level from style reference."""
        if style is None:
            return None
        
        # Common heading style patterns
        if style.startswith('Heading'):
            try:
                return int(style.replace('Heading', ''))
            except ValueError:
                pass
        elif style.startswith('heading'):
            try:
                return int(style.replace('heading', ''))
            except ValueError:
                pass
        elif style.startswith('Head'):
            try:
                return int(style.replace('Head', ''))
            except ValueError:
                pass
        
        return None
    
    def _parse_run_element(self, r_element: ET.Element) -> Dict[str, Any]:
        """Parse a run element and extract text and formatting."""
        r_pr = find_element(r_element, 'rPr')
        
        # Extract text
        t_elem = find_element(r_element, 't')
        text = t_elem.text if t_elem is not None and t_elem.text else ''
        
        # Extract formatting properties
        bold = False
        italic = False
        underline = False
        font_name = None
        font_size = None
        color = None
        
        if r_pr is not None:
            bold = find_element(r_pr, 'b') is not None
            italic = find_element(r_pr, 'i') is not None
            underline = find_element(r_pr, 'u') is not None
            
            # Font name
            r_fonts = find_element(r_pr, 'rFonts')
            if r_fonts is not None:
                font_name = get_element_attribute(r_fonts, 'ascii') or get_element_attribute(r_fonts, 'hAnsi')
            
            # Font size (in half-points, convert to points)
            sz = find_element(r_pr, 'sz')
            if sz is not None:
                size_val = get_element_attribute(sz, 'val')
                if size_val:
                    try:
                        font_size = float(size_val) / 2.0
                    except ValueError:
                        pass
            
            # Color
            color_elem = find_element(r_pr, 'color')
            if color_elem is not None:
                color = get_element_attribute(color_elem, 'val')
        
        return {
            'text': text,
            'bold': bold,
            'italic': italic,
            'underline': underline,
            'font_name': font_name,
            'font_size': font_size,
            'color': color
        }
    
    def _extract_hyperlinks(self, p_element: ET.Element, rels_manifest: Dict) -> List[Dict]:
        """Extract hyperlinks from paragraph."""
        hyperlinks = []
        hyperlink_elements = find_elements(p_element, 'hyperlink', namespace='r')
        
        for hl_elem in hyperlink_elements:
            r_id = get_element_attribute(hl_elem, 'id', namespace='r')
            if r_id and r_id in rels_manifest:
                target = rels_manifest[r_id].get('Target')
                
                # Extract display text from runs within hyperlink
                text_parts = []
                for run in find_elements(hl_elem, 'r'):
                    t_elem = find_element(run, 't')
                    if t_elem is not None and t_elem.text:
                        text_parts.append(t_elem.text)
                
                display_text = ''.join(text_parts)
                
                if display_text or target:
                    hyperlinks.append({
                        'text': display_text,
                        'target': target
                    })
        
        return hyperlinks
