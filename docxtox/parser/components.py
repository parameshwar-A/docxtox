"""Concrete component implementations for DOCX parsing using Composite pattern."""

from typing import Dict, Any
from xml.etree import ElementTree as ET
from docxtox.doctools.xml_helpers import find_elements, find_element, strip_namespace, get_element_attribute
from docxtox.config import ExtractionConfig
from .composite import CompositeComponent, LeafComponent
from docxtox.logger_config import get_logger


class DocumentComponent(CompositeComponent):
    """Root document component."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse document element."""
        logger = get_logger("docx_parser")
        logger.debug("Parsing DocumentComponent")
        
        self.data = {
            'type': 'document',
            'namespace': element.tag
        }
        
        # Find and parse body
        body = find_element(element, 'body')
        if body is not None:
            logger.debug("Found body element, parsing BodyComponent")
            from .components import BodyComponent
            body_component = BodyComponent(self.config)
            body_component.parse(body, context)
            self.add_child(body_component)
        else:
            logger.warning("No body element found in document")


class BodyComponent(CompositeComponent):
    """Body container component."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse body element and its children."""
        logger = get_logger("docx_parser")
        logger.debug("Parsing BodyComponent")
        
        self.data = {
            'type': 'body',
        }
        
        # Parse all child elements (paragraphs, tables, etc.)
        def process_element(elem):
            count = 0
            for child in elem:
                tag = strip_namespace(child.tag)
                
                if tag == 'sdt':
                    logger.debug("Found sdt element, flattening content")
                    sdt_content = find_element(child, 'sdtContent')
                    if sdt_content is not None:
                        count += process_element(sdt_content)
                    continue
                
                if not self.should_parse(tag):
                    logger.debug(f"Skipping element based on config: {tag}")
                    continue
                
                # Route to appropriate component based on tag
                if tag == 'p':
                    logger.debug(f"Found paragraph element, parsing ParagraphComponent")
                    from .components import ParagraphComponent
                    component = ParagraphComponent(self.config)
                elif tag == 'tbl':
                    logger.debug(f"Found table element, parsing TableComponent")
                    from .components import TableComponent
                    component = TableComponent(self.config)
                else:
                    # Skip unknown elements for now
                    logger.debug(f"Skipping unknown element type: {tag}")
                    continue
                
                component.parse(child, context)
                self.add_child(component)
                count += 1
            return count
            
        child_count = process_element(element)
        
        logger.debug(f"BodyComponent parsed {child_count} children")


class ParagraphComponent(CompositeComponent):
    """Paragraph component containing runs and properties."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse paragraph element."""
        logger = get_logger("docx_parser")
        logger.debug("Parsing ParagraphComponent")
        
        # Extract paragraph properties
        p_pr = find_element(element, 'pPr')
        alignment = None
        style = None
        
        if p_pr is not None:
            jc = find_element(p_pr, 'jc')
            if jc is not None:
                val = get_element_attribute(jc, 'val')
                from docxtox.config.constants import ALIGNMENT_MAP
                alignment = ALIGNMENT_MAP.get(val, val)
            
            p_style = find_element(p_pr, 'pStyle')
            if p_style is not None:
                style = get_element_attribute(p_style, 'val')
                
            sect_pr = find_element(p_pr, 'sectPr')
            if sect_pr is not None:
                type_elem = find_element(sect_pr, 'type')
                if type_elem is not None:
                    section_break = get_element_attribute(type_elem, 'val')
                else:
                    section_break = 'nextPage'
        
        self.data = {
            'type': 'paragraph',
            'alignment': alignment,
            'style': style,
            'section_break': section_break if 'section_break' in locals() else None
        }
        
        logger.debug(f"Paragraph properties - alignment: {alignment}, style: {style}, section_break: {self.data['section_break']}")
        
        # Parse runs and other inline elements
        def process_inline(elem):
            count = 0
            for child in elem:
                tag = strip_namespace(child.tag)
                
                if tag == 'sdt':
                    logger.debug("Found inline sdt element, flattening content")
                    sdt_content = find_element(child, 'sdtContent')
                    if sdt_content is not None:
                        count += process_inline(sdt_content)
                    continue
                
                if not self.should_parse(tag):
                    logger.debug(f"Skipping inline element based on config: {tag}")
                    continue
                
                if tag == 'r':
                    logger.debug("Found run element, parsing RunComponent")
                    from .components import RunComponent
                    component = RunComponent(self.config)
                    component.parse(child, context)
                    self.add_child(component)
                    count += 1
                elif tag == 'hyperlink':
                    logger.debug("Found hyperlink element, parsing HyperlinkComponent")
                    from .components import HyperlinkComponent
                    component = HyperlinkComponent(self.config)
                    component.parse(child, context)
                    self.add_child(component)
                    count += 1
                elif tag == 'pic':
                    logger.debug("Found pic element, parsing ImageComponent")
                    from .components import ImageComponent
                    component = ImageComponent(self.config)
                    component.parse(child, context)
                    self.add_child(component)
                    count += 1
                elif tag == 'bookmarkStart':
                    logger.debug("Found bookmarkStart element")
                    b_id = get_element_attribute(child, 'id')
                    b_name = get_element_attribute(child, 'name')
                    if 'bookmarks' not in self.data:
                        self.data['bookmarks'] = []
                    self.data['bookmarks'].append({'id': b_id or '', 'name': b_name or ''})
            return count

        child_count = process_inline(element)
        
        logger.debug(f"ParagraphComponent parsed {child_count} children")


class RunComponent(CompositeComponent):
    """Run component containing text and formatting."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse run element."""
        logger = get_logger("docx_parser")
        logger.debug("Parsing RunComponent")
        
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
        
        logger.debug(f"Run formatting - bold: {bold}, italic: {italic}, underline: {underline}")
        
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
        
        # Parse text, tabs, and breaks in order
        for child in element:
            tag = strip_namespace(child.tag)
            if tag == 't':
                from .components import TextComponent
                component = TextComponent(self.config)
                component.parse(child, context)
                self.add_child(component)
            elif tag == 'tab':
                from .components import TextComponent
                component = TextComponent(self.config)
                elem = ET.Element('t')
                elem.text = '\t'
                component.parse(elem, context)
                self.add_child(component)
            elif tag == 'br':
                from .components import BreakComponent
                component = BreakComponent(self.config)
                component.parse(child, context)
                self.add_child(component)
        
        # Parse drawing elements (images)
        drawing = find_element(element, 'drawing')
        if drawing is not None:
            logger.debug("Found drawing element, looking for images")
            
            # Extract wrap metadata
            wrap_mode = "inline"
            
            # Find anchor or inline
            anchor = None
            for child in drawing:
                if strip_namespace(child.tag) == 'anchor':
                    anchor = child
                    break
                    
            if anchor is not None:
                wrap_mode = "anchor"  # fallback
                for child in anchor:
                    tag = strip_namespace(child.tag)
                    if tag.startswith('wrap'):
                        wrap_mode = tag
                        break
                        
            # Look for pic element within drawing
            for child in drawing.iter():
                tag = strip_namespace(child.tag)
                if tag == 'pic':
                    logger.debug("Found pic element in drawing, parsing ImageComponent")
                    from .components import ImageComponent
                    component = ImageComponent(self.config)
                    component.parse(child, context)
                    component.data['wrap_mode'] = wrap_mode
                    self.add_child(component)
                    break


class TextComponent(LeafComponent):
    """Leaf component for text content."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse text element."""
        self.data = {
            'type': 'text',
            'content': element.text or ''
        }


class BreakComponent(LeafComponent):
    """Leaf component for document breaks."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse break element."""
        br_type = get_element_attribute(element, 'type') or 'textWrapping'
        self.data = {
            'type': 'break',
            'break_type': br_type
        }


class HyperlinkComponent(CompositeComponent):
    """Hyperlink component."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse hyperlink element."""
        rels_manifest = context.get('rels_manifest', {})
        r_id = get_element_attribute(element, 'id', namespace='r')
        anchor = get_element_attribute(element, 'anchor', namespace='w')
        target = None
        
        if r_id and r_id in rels_manifest:
            target = rels_manifest[r_id].get('Target')
        
        self.data = {
            'type': 'hyperlink',
            'target': target if self.config and self.config.include_hyperlinks else None,
            'anchor': anchor,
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
        logger = get_logger("docx_parser")
        logger.debug("Parsing TableCellComponent")
        
        # Extract cell properties
        tc_pr = find_element(element, 'tcPr')
        width = None
        colspan = None
        rowspan = None
        
        if tc_pr is not None:
            tc_w = find_element(tc_pr, 'tcW')
            if tc_w is not None:
                width = get_element_attribute(tc_w, 'w')
            
            grid_span = find_element(tc_pr, 'gridSpan')
            if grid_span is not None:
                colspan_val = get_element_attribute(grid_span, 'val')
                if colspan_val:
                    try:
                        colspan = int(colspan_val)
                    except ValueError:
                        colspan = None
            
            v_merge = find_element(tc_pr, 'vMerge')
            if v_merge is not None:
                v_merge_val = get_element_attribute(v_merge, 'val')
                if v_merge_val == 'restart':
                    rowspan = 'restart'
                else:
                    rowspan = 'continue'
        
        self.data = {
            'type': 'table_cell',
            'width': width,
            'colspan': colspan,
            'rowspan': rowspan,
        }
        
        logger.debug(f"Cell properties - width: {width}, colspan: {colspan}, rowspan: {rowspan}")
        
        # Parse paragraphs within cell
        child_count = 0
        for child in element:
            tag = strip_namespace(child.tag)
            if tag == 'p':
                logger.debug("Found paragraph in table cell")
                from .components import ParagraphComponent
                component = ParagraphComponent(self.config)
                component.parse(child, context)
                self.add_child(component)
                child_count += 1
        
        logger.debug(f"TableCellComponent parsed {child_count} paragraphs")


class TableRowComponent(CompositeComponent):
    """Table row component."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse table row element."""
        logger = get_logger("docx_parser")
        logger.debug("Parsing TableRowComponent")
        
        # Extract row properties
        tr_pr = find_element(element, 'trPr')
        is_header = False
        
        if tr_pr is not None:
            # Check if this is a header row
            cnf_style = find_element(tr_pr, 'cnfStyle')
            if cnf_style is not None:
                val = get_element_attribute(cnf_style, 'val')
                if val and val.startswith('00'):  # First row style
                    is_header = True
        
        self.data = {
            'type': 'table_row',
            'is_header': is_header,
        }
        
        logger.debug(f"Row properties - is_header: {is_header}")
        
        # Parse cells within row
        child_count = 0
        for child in element:
            tag = strip_namespace(child.tag)
            if tag == 'tc':
                logger.debug("Found table cell in row")
                from .components import TableCellComponent
                component = TableCellComponent(self.config)
                component.parse(child, context)
                self.add_child(component)
                child_count += 1
        
        logger.debug(f"TableRowComponent parsed {child_count} cells")


class TableComponent(CompositeComponent):
    """Table component for HTML table generation."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse table element."""
        logger = get_logger("docx_parser")
        logger.debug("Parsing TableComponent")
        
        # Extract table properties
        tbl_pr = find_element(element, 'tblPr')
        style = None
        
        if tbl_pr is not None:
            tbl_style = find_element(tbl_pr, 'tblStyle')
            if tbl_style is not None:
                style = get_element_attribute(tbl_style, 'val')
        
        # Extract grid info
        tbl_grid = find_element(element, 'tblGrid')
        columns_count = 0
        if tbl_grid is not None:
            grid_cols = find_elements(tbl_grid, 'gridCol')
            columns_count = len(grid_cols)
        
        self.data = {
            'type': 'table',
            'style': style,
            'columns_count': columns_count,
        }
        
        logger.debug(f"Table properties - style: {style}, columns_count: {columns_count}")
        
        # Parse rows within table
        child_count = 0
        for child in element:
            tag = strip_namespace(child.tag)
            if tag == 'tr':
                logger.debug("Found table row in table")
                from .components import TableRowComponent
                component = TableRowComponent(self.config)
                component.parse(child, context)
                self.add_child(component)
                child_count += 1
        
        logger.debug(f"TableComponent parsed {child_count} rows")


class ImageComponent(LeafComponent):
    """Image component for embedded images."""
    
    def parse(self, element: ET.Element, context: Dict[str, Any]) -> None:
        """Parse image element (pic)."""
        logger = get_logger("docx_parser")
        logger.debug("Parsing ImageComponent")
        
        # Extract relationship ID from blip element
        # Structure: pic:pic -> pic:blipFill -> a:blip with r:embed
        rel_id = None
        
        # Try to find blipFill first (pic namespace)
        blip_fill = find_element(element, 'blipFill', namespace='pic')
        if blip_fill is not None:
            logger.debug("Found blipFill element in 'pic' namespace")
            # Then find blip within blipFill (a namespace)
            blip = find_element(blip_fill, 'blip', namespace='a')
            if blip is not None:
                rel_id = get_element_attribute(blip, 'embed', namespace='r')
                logger.debug(f"Found blip element with rel_id: {rel_id}")
        else:
            # Fallback: try direct search for blip
            logger.debug("blipFill not found, trying direct blip search")
            for child in element.iter():
                tag = strip_namespace(child.tag)
                if tag == 'blip':
                    rel_id = get_element_attribute(child, 'embed', namespace='r')
                    logger.debug(f"Found blip element via iteration with rel_id: {rel_id}")
                    break
        
        logger.debug(f"Image rel_id: {rel_id}")
        
        # Extract dimensions from spPr (also in 'a' namespace)
        sp_pr = find_element(element, 'spPr', namespace='a')
        width = None
        height = None
        if sp_pr is not None:
            xfrm = find_element(sp_pr, 'xfrm', namespace='a')
            if xfrm is not None:
                ext = find_element(xfrm, 'ext', namespace='a')
                if ext is not None:
                    width = get_element_attribute(ext, 'cx')
                    height = get_element_attribute(ext, 'cy')
                    if width:
                        try:
                            width = int(width)
                        except ValueError:
                            width = None
                    if height:
                        try:
                            height = int(height)
                        except ValueError:
                            height = None
        
        logger.debug(f"Image dimensions - width: {width}, height: {height}")
        
        # Extract alt text from docPr
        doc_pr = find_element(element, 'docPr')
        alt_text = None
        if doc_pr is not None:
            alt_text = get_element_attribute(doc_pr, 'description')
        
        logger.debug(f"Image alt text: {alt_text}")
        
        self.data = {
            'type': 'image',
            'rel_id': rel_id,
            'width': width,
            'height': height,
            'alt_text': alt_text,
        }
