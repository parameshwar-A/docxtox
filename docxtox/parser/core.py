"""Core parser engine using Composite pattern for document construction."""

import xml.etree.ElementTree as ET
import html
import tempfile
from typing import Dict, Any, Optional, Tuple, Union
from pathlib import Path

from .models import Document, Paragraph, TextRun, Hyperlink, Image, Table, Bookmark, TOCItem, BreakItem, HeaderFooter, FieldInstruction
from .exceptions import InvalidStructureError, ExtractionError, DocxParseError
from docxtox.doctools.xml_helpers import find_element
from docxtox.doctools.extract import extract_docx
from docxtox.config import ExtractionConfig, ExtractionMode
from .components import DocumentComponent
from docxtox.logger_config import get_logger


class DocumentBuilder:
    """Builder using Composite pattern for document construction."""

    def __init__(self, extraction_dir: str, config: Optional[ExtractionConfig] = None, images_output_dir: Optional[str] = None, tables_output_dir: Optional[str] = None):
        """
        Initialize the document builder.

        Args:
            extraction_dir: Path to the extracted DOCX directory
            config: Extraction configuration (defaults to full extraction)
            images_output_dir: Path to directory for extracted images
            tables_output_dir: Path to directory for extracted table HTML files
        """
        self.logger = get_logger("docx_parser")
        self.extraction_dir = Path(extraction_dir)
        self.document_path = self.extraction_dir / "word" / "document.xml"
        self.rels_path = self.extraction_dir / "word" / "_rels" / "document.xml.rels"
        self.styles_path = self.extraction_dir / "word" / "styles.xml"
        self.media_dir = self.extraction_dir / "word" / "media"
        self.images_output_dir = Path(images_output_dir) if images_output_dir else None
        self.tables_output_dir = Path(tables_output_dir) if tables_output_dir else None
        self.config = config or ExtractionConfig(mode=ExtractionMode.FULL)
        self._table_counter = 0  # Counter for sequential table numbering

        self.logger.debug(f"Initializing DocumentBuilder with extraction_dir: {extraction_dir}")
        self.logger.debug(f"Images output directory: {images_output_dir}")
        self.logger.debug(f"Tables output directory: {tables_output_dir}")
        self.logger.debug(f"Config mode: {self.config.mode}")

        self._validate_structure()

        # Create tables output directory if specified (images_output_dir is created lazily when an image is extracted)
        if self.tables_output_dir:
            self.tables_output_dir.mkdir(parents=True, exist_ok=True)
            self.logger.debug(f"Created tables output directory: {self.tables_output_dir}")

    def _validate_structure(self) -> None:
        """Validate that required files exist."""
        if not self.document_path.exists():
            raise InvalidStructureError(
                f"Document file not found: {self.document_path}"
            )

        if not self.rels_path.exists():
            raise InvalidStructureError(
                f"Relationships file not found: {self.rels_path}"
            )

    def _parse_relationships(self) -> Dict[str, Dict[str, str]]:
        """Parse the relationships file."""
        rels_manifest = {}

        try:
            self.logger.debug(f"Parsing relationships from: {self.rels_path}")
            tree = ET.parse(str(self.rels_path))
            root = tree.getroot()

            for rel in root:
                r_id = rel.get("Id")
                r_type = rel.get("Type")
                target = rel.get("Target")

                if r_id:
                    rels_manifest[r_id] = {"Type": r_type, "Target": target}
            
            self.logger.debug(f"Found {len(rels_manifest)} relationships")
        except Exception as e:
            self.logger.error(f"Failed to parse relationships: {e}")
            raise ExtractionError(f"Failed to parse relationships: {e}")

        return rels_manifest

    def _parse_styles(self) -> Dict[str, Any]:
        """Parse the styles file if it exists."""
        styles_manifest = {}

        if not self.styles_path.exists():
            return styles_manifest

        try:
            tree = ET.parse(str(self.styles_path))
            root = tree.getroot()

            from docxtox.doctools.xml_helpers import find_elements
            for style in find_elements(root, "style"):
                style_id = style.get("styleId")
                if style_id:
                    styles_manifest[style_id] = {
                        "type": style.get("type"),
                        "name": style.get("name"),
                    }
        except Exception as e:
            print(f"Warning: Failed to parse styles: {e}")

        return styles_manifest

    def build(self) -> Document:
        """
        Build the document model using Composite pattern.

        Returns:
            Document model with extracted content
        """
        self.logger.info("Starting document parsing")
        
        # Parse supporting files
        rels_manifest = self._parse_relationships()
        styles_manifest = self._parse_styles()

        # Build context for components
        context = {
            "rels_manifest": rels_manifest,
            "styles_manifest": styles_manifest,
            "extraction_dir": str(self.extraction_dir),
            "config": self.config,
        }

        # Parse document using Composite pattern
        try:
            self.logger.debug(f"Parsing document from: {self.document_path}")
            tree = ET.parse(str(self.document_path))
            root = tree.getroot()

            # Create root document component
            document_component = DocumentComponent(self.config)
            document_component.parse(root, context)

            # Convert composite tree to Pydantic models
            document = self._composite_to_document(document_component, rels_manifest)
            
            # Parse headers and footers
            headers, footers = self._parse_headers_footers(root, rels_manifest, context)
            document.headers = headers
            document.footers = footers
            
            self.logger.info(f"Document parsing completed. Found {len(document.paragraphs)} paragraphs, {len(document.tables)} tables")

            return document

        except Exception as e:
            self.logger.error(f"Failed to parse document: {e}")
            raise ExtractionError(f"Failed to parse document: {e}")

    def _extract_image_file(self, rel_id: str, rels_manifest: Dict[str, Dict[str, str]]) -> Optional[str]:
        """
        Extract image file based on relationship ID and copy to output directory.
        
        Args:
            rel_id: Relationship ID for the image
            rels_manifest: Relationships manifest from document.xml.rels
        
        Returns:
            Path to extracted image file, or None if extraction failed
        """
        self.logger.debug(f"Extracting image with rel_id: {rel_id}")
        
        if rel_id not in rels_manifest:
            self.logger.warning(f"Rel_id {rel_id} not found in relationships manifest")
            return None
        
        rel_data = rels_manifest[rel_id]
        target = rel_data.get('Target')
        
        if not target:
            self.logger.warning(f"No target found for rel_id: {rel_id}")
            return None
        
        self.logger.debug(f"Image target path: {target}")
        
        # Resolve the target path relative to the document directory
        # Target is usually like "media/image1.png"
        if target.startswith('media/'):
            source_path = self.extraction_dir / "word" / target
        else:
            source_path = self.extraction_dir / "word" / target
        
        if not source_path.exists():
            self.logger.warning(f"Image file not found: {source_path}")
            return None
        
        self.logger.debug(f"Image source path: {source_path}")
        
        # Copy to output directory if specified (create lazily on first image)
        if self.images_output_dir:
            import shutil
            self.images_output_dir.mkdir(parents=True, exist_ok=True)
            filename = source_path.name
            dest_path = self.images_output_dir / filename
            
            # Handle duplicate filenames
            counter = 1
            while dest_path.exists():
                stem = source_path.stem
                suffix = source_path.suffix
                dest_path = self.images_output_dir / f"{stem}_{counter}{suffix}"
                counter += 1
            
            try:
                shutil.copy2(source_path, dest_path)
                self.logger.info(f"Extracted image to: {dest_path}")
                return str(dest_path)
            except Exception as e:
                self.logger.error(f"Failed to copy image: {e}")
                return None
        
        return str(source_path)

    def _composite_to_document(self, document_component: DocumentComponent, rels_manifest: Dict[str, Dict[str, str]]) -> Document:
        """
        Convert composite component tree to Pydantic Document model.

        Args:
            document_component: Root document component
            rels_manifest: Relationships manifest for image extraction

        Returns:
            Document model
        """
        paragraphs = []
        tables = []
        body_order = []
        toc = []
        body_component = None

        # Find body component
        for child in document_component.get_children():
            if child.data.get("type") == "body":
                body_component = child
                break

        if body_component is None:
            return Document(paragraphs=[], tables=[])

        # Process paragraphs and tables from body
        for child in body_component.get_children():
            child_type = child.data.get("type")
            if child_type == "paragraph":
                paragraph = self._component_to_paragraph(child, rels_manifest)
                paragraphs.append(paragraph)
                body_order.append(("paragraph", len(paragraphs) - 1))
                
                # Extract TOC Item if paragraph style is a TOC style
                if paragraph.style and paragraph.style.startswith('TOC'):
                    try:
                        level = int(paragraph.style.replace('TOC', ''))
                    except ValueError:
                        level = 1
                    
                    target_bookmark = None
                    if paragraph.hyperlinks:
                        target_bookmark = paragraph.hyperlinks[0].anchor
                        
                    # Use paragraph text, optionally stripping page number (tab separated usually)
                    toc_text = paragraph.text.strip()
                    if '\t' in toc_text:
                        # Assuming the page number is after the last tab
                        parts = toc_text.rsplit('\t', 1)
                        if parts[1].strip().isdigit():
                            toc_text = parts[0].strip()
                    
                    if toc_text:
                        toc.append(TOCItem(text=toc_text, level=level, target_bookmark=target_bookmark))
                        
            elif child_type == "table":
                table = self._component_to_table(child)
                tables.append(table)
                body_order.append(("table", len(tables) - 1))

        return Document(paragraphs=paragraphs, tables=tables, body_order=body_order, toc=toc)

    def _explore_component_tree(self, component, callback, context=None):
        """
        Recursively explore component tree and apply callback to matching components.
        
        Args:
            component: Root component to explore
            callback: Function to call on each component (signature: callback(component, context))
            context: Optional context data to pass to callback
        """
        # Apply callback to current component
        callback(component, context)
        
        # Recursively explore children
        for child in component.get_children():
            self._explore_component_tree(child, callback, context)

    def _component_to_paragraph(self, paragraph_component, rels_manifest: Dict[str, Dict[str, str]]) -> Paragraph:
        """Convert paragraph component to Paragraph model using recursive exploration."""
        self.logger.debug("Converting paragraph component to Paragraph model")
        
        runs = []
        images = []
        hyperlinks = []
        full_text = []
        breaks = []

        # Recursive exploration function
        def explore_component(component, data):
            child_type = component.data.get("type")
            self.logger.debug(f"Exploring component of type: {child_type}")
            
            if child_type == "run":
                # Check if this run is inside a hyperlink, if so we don't add to full_text directly
                # because the hyperlink will add it. Actually, wait: we DO want the runs to be added to the paragraph's run list,
                # but adding to full_text will duplicate it if we also add hyperlink.text.
                # Since hyperlink.text is just composed of these same runs, we can simply NOT add hyperlink.text to full_text,
                # and just rely on the individual run components to supply the text!
                run = self._component_to_run(component)
                if run.text:
                    runs.append(run)
                    full_text.append(run.text)
                    
            elif child_type == "image":
                self.logger.debug("Found image component, converting to Image model")
                image = self._component_to_image(component, rels_manifest)
                images.append(image)
                self.logger.debug(f"Added image to paragraph: {image.rel_id}")
                
            elif child_type == "hyperlink":
                hyperlink = self._component_to_hyperlink(component)
                hyperlinks.append(hyperlink)
                # DO NOT append hyperlink.text to full_text, because its child runs will be explored
                # and their text will be appended automatically!
                
            elif child_type == "break":
                break_type = component.data.get("break_type")
                if break_type in ["page", "column"]:
                    breaks.append(BreakItem(break_type=break_type))

        # Recursively explore all children
        self._explore_component_tree(paragraph_component, explore_component, None)
        
        # Extract bookmarks
        bookmarks_data = paragraph_component.data.get("bookmarks", [])
        bookmarks = [Bookmark(id=b['id'], name=b['name']) for b in bookmarks_data]

        # Extract paragraph-level section break
        section_break = paragraph_component.data.get("section_break")
        if section_break:
            breaks.append(BreakItem(break_type=section_break))

        # Optimize run formatting
        default_run_formatting = None
        if runs:
            formatting_attrs = ['bold', 'italic', 'underline', 'strike', 'highlight', 'font_name', 'font_size', 'color', 'style']
            attr_counts = {attr: {} for attr in formatting_attrs}
            
            for run in runs:
                for attr in formatting_attrs:
                    val = getattr(run, attr)
                    if val is not None and val is not False:
                        attr_counts[attr][val] = attr_counts[attr].get(val, 0) + 1
            
            default_formatting = {}
            for attr in formatting_attrs:
                if attr_counts[attr]:
                    # Get the most common value
                    best_val, count = max(attr_counts[attr].items(), key=lambda x: x[1])
                    
                    # For booleans, we can only hoist True if ALL runs have it as True,
                    # because we can't express False in the optimized JSON output.
                    if isinstance(best_val, bool):
                        if count == len(runs) and count > 1:
                            default_formatting[attr] = best_val
                    else:
                        # For strings/numbers, hoist if it appears more than once
                        if count > 1:
                            default_formatting[attr] = best_val
            
            # Apply the defaults
            if default_formatting:
                for run in runs:
                    for attr, default_val in default_formatting.items():
                        if getattr(run, attr) == default_val:
                            # Reset to default so it gets stripped
                            if isinstance(default_val, bool):
                                setattr(run, attr, False)
                            else:
                                setattr(run, attr, None)
                default_run_formatting = default_formatting

        self.logger.debug(f"Paragraph conversion complete - runs: {len(runs)}, images: {len(images)}, hyperlinks: {len(hyperlinks)}")

        return Paragraph(
            text="".join(full_text),
            runs=runs,
            default_run_formatting=default_run_formatting,
            images=images,
            alignment=paragraph_component.data.get("alignment"),
            style=paragraph_component.data.get("style"),
            heading_level=None,  # TODO: extract from style
            hyperlinks=hyperlinks,
            bookmarks=bookmarks,
            breaks=breaks,
        )

    def _component_to_run(self, run_component) -> TextRun:
        """Convert run component to TextRun model."""
        text = ""
        for child in run_component.get_children():
            if child.data.get("type") == "text":
                text = child.data.get("content", "")
                break

        return TextRun(
            text=text,
            bold=run_component.data.get("bold") or False,
            italic=run_component.data.get("italic") or False,
            underline=run_component.data.get("underline") or False,
            strike=run_component.data.get("strike") or False,
            highlight=run_component.data.get("highlight"),
            font_name=run_component.data.get("font_name"),
            font_size=run_component.data.get("font_size"),
            color=run_component.data.get("color"),
        )

    def _component_to_hyperlink(self, hyperlink_component) -> Hyperlink:
        """Convert hyperlink component to Hyperlink model."""
        text_parts = []
        for child in hyperlink_component.get_children():
            if child.data.get("type") == "run":
                run = self._component_to_run(child)
                if run.text:
                    text_parts.append(run.text)

        return Hyperlink(
            text="".join(text_parts), 
            target=hyperlink_component.data.get("target"),
            anchor=hyperlink_component.data.get("anchor")
        )

    def _component_to_image(self, image_component, rels_manifest: Dict[str, Dict[str, str]]) -> Image:
        """Convert image component to Image model."""
        rel_id = image_component.data.get("rel_id")
        
        # Extract the image file using the relationship ID
        extracted_path = None
        original_path = ""
        
        if rel_id:
            # Get the original path from rels_manifest
            if rel_id in rels_manifest:
                target = rels_manifest[rel_id].get('Target', '')
                original_path = f"word/{target}" if target else ""
            
            # Extract and copy the image file
            extracted_path = self._extract_image_file(rel_id, rels_manifest)
        
        return Image(
            rel_id=rel_id or "",
            original_path=original_path,
            extracted_path=extracted_path,
            width=image_component.data.get("width"),
            height=image_component.data.get("height"),
            alt_text=image_component.data.get("alt_text"),
            wrap_mode=image_component.data.get("wrap_mode"),
        )

    def _component_to_table(self, table_component) -> Table:
        """Convert table component to Table model with HTML file generation."""
        self.logger.debug("Converting table component to Table model")
        
        self._table_counter += 1
        table_number = self._table_counter
        
        # Extract table properties
        style = table_component.data.get("style")
        columns_count = table_component.data.get("columns_count", 0)
        
        # Determine if minification is enabled
        minify = self.config and self.config.minify
        
        # Generate HTML table
        rows = table_component.get_children()
        rows_count = len(rows)

        # Pass 1: Logical grid calculation
        grid = {}
        for r_idx, row_component in enumerate(rows):
            logical_c_idx = 0
            for cell_idx, cell_component in enumerate(row_component.get_children()):
                # Skip logically covered columns (from previous row rowspans)
                while grid.get((r_idx, logical_c_idx), {}).get('covered'):
                    logical_c_idx += 1
                
                colspan = cell_component.data.get("colspan") or 1
                try:
                    colspan = int(colspan)
                except ValueError:
                    colspan = 1
                
                vmerge = cell_component.data.get("rowspan")
                is_continue = (vmerge == 'continue')
                
                grid[(r_idx, logical_c_idx)] = {
                    'component': cell_component,
                    'colspan': colspan,
                    'rowspan': 1,
                    'is_continue': is_continue,
                }
                
                # If it's a continue, find the corresponding 'restart' cell above it and increment its rowspan
                if is_continue:
                    for prev_r in range(r_idx - 1, -1, -1):
                        if (prev_r, logical_c_idx) in grid and not grid[(prev_r, logical_c_idx)]['is_continue']:
                            grid[(prev_r, logical_c_idx)]['rowspan'] += 1
                            break
                
                # Fill covered cells in current row (for colspan)
                for c in range(1, colspan):
                    grid[(r_idx, logical_c_idx + c)] = {'covered': True}
                    
                logical_c_idx += colspan

        # Pass 2: HTML Generation
        html_parts = []
        if minify:
            html_parts.append('<table style="border-collapse:collapse;border:1px solid black">')
        else:
            html_parts.append('<table style="border-collapse: collapse; border: 1px solid black;">')
            
        for r_idx, row_component in enumerate(rows):
            row_data = row_component.data
            is_header = row_data.get("is_header", False)
            
            if minify:
                if is_header:
                    html_parts.append('<thead><tr>')
                else:
                    html_parts.append('<tr>')
            else:
                if is_header:
                    html_parts.append('<thead>\n<tr>')
                else:
                    html_parts.append('<tr>')
            
            logical_c_idx = 0
            for cell_component in row_component.get_children():
                while grid.get((r_idx, logical_c_idx), {}).get('covered'):
                    logical_c_idx += 1
                    
                cell_info = grid.get((r_idx, logical_c_idx), {})
                colspan = cell_info.get('colspan', 1)
                rowspan = cell_info.get('rowspan', 1)
                is_continue = cell_info.get('is_continue', False)
                
                if not is_continue:
                    # Build cell attributes
                    if minify:
                        cell_attrs = ['style="border:1px solid black;padding:8px"']
                    else:
                        cell_attrs = ['style="border: 1px solid black; padding: 8px;"']
                        
                    if colspan > 1:
                        cell_attrs.append(f'colspan="{colspan}"')
                    if rowspan > 1:
                        cell_attrs.append(f'rowspan="{rowspan}"')
                    
                    # Get cell content by recursively extracting text from paragraphs
                    cell_content = self._extract_cell_text(cell_component)
                    # Escape HTML content for JSON compatibility
                    cell_content = html.escape(cell_content)
                    
                    if is_header:
                        html_parts.append(f'<th {" ".join(cell_attrs)}>{cell_content}</th>')
                    else:
                        html_parts.append(f'<td {" ".join(cell_attrs)}>{cell_content}</td>')
                
                logical_c_idx += colspan
            
            if minify:
                if is_header:
                    html_parts.append('</tr></thead>')
                else:
                    html_parts.append('</tr>')
            else:
                if is_header:
                    html_parts.append('</tr>\n</thead>')
                else:
                    html_parts.append('</tr>')
        
        html_parts.append('</table>')
        
        if minify:
            html_string = "".join(html_parts)
        else:
            html_string = "\n".join(html_parts)
        
        # Save HTML to file if tables_output_dir is specified
        html_path = ""
        if self.tables_output_dir:
            filename = f"table_{table_number}.html"
            html_path = str(self.tables_output_dir / filename)
            try:
                with open(html_path, 'w', encoding='utf-8') as f:
                    f.write(html_string)
                self.logger.info(f"Saved table HTML to: {html_path}")
            except Exception as e:
                self.logger.error(f"Failed to save table HTML: {e}")
                html_path = ""
        
        self.logger.debug(f"Table conversion complete - rows: {rows_count}, columns: {columns_count}")
        
        return Table(
            table_number=table_number,
            html_path=html_path,
            html_content=html_string,
            rows_count=rows_count,
            columns_count=columns_count,
            style=style,
        )

    def _extract_cell_text(self, cell_component) -> str:
        """Extract text content from table cell component without duplicates."""
        text_parts = []
        seen_texts = set()  # Track seen texts to avoid duplicates
        
        def extract_text(component, data):
            child_type = component.data.get("type")
            if child_type == "text":
                text_content = component.data.get("content", "")
                if text_content and text_content not in seen_texts:
                    text_parts.append(text_content)
                    seen_texts.add(text_content)
            elif child_type == "run":
                for child in component.get_children():
                    extract_text(child, data)
            elif child_type == "paragraph":
                for child in component.get_children():
                    extract_text(child, data)
        
        self._explore_component_tree(cell_component, extract_text, None)
        
        return " ".join(text_parts)

    def _remove_false_values(self, data: Any) -> Any:
        """
        Remove False values from nested dict/list structures for LLM token efficiency.
        Keeps True values and removes False, None, and empty values.
        
        Args:
            data: Data to clean (dict, list, or primitive)
        
        Returns:
            Cleaned data with False values removed
        """
        if isinstance(data, dict):
            return {
                k: self._remove_false_values(v)
                for k, v in data.items()
                if v is not None and v is not False and v != [] and v != ""
            }
        elif isinstance(data, list):
            return [
                self._remove_false_values(item)
                for item in data
                if item is not None and item is not False
            ]
        else:
            return data

    def _parse_headers_footers(self, root: ET.Element, rels_manifest: Dict[str, Dict[str, str]], context: Dict[str, Any]) -> Tuple[list[HeaderFooter], list[HeaderFooter]]:
        """
        Parse headers and footers from document section properties.
        
        Args:
            root: XML root element of document.xml
            rels_manifest: Relationships manifest
            context: Parsing context
            
        Returns:
            Tuple of (headers, footers) lists
        """
        headers = []
        footers = []
        
        try:
            # Find section properties which contain header/footer references
            from docxtox.doctools.xml_helpers import strip_namespace
            
            for elem in root.iter():
                tag = strip_namespace(elem.tag)
                
                if tag == 'sectPr':
                    # Look for header references
                    for child in elem:
                        child_tag = strip_namespace(child.tag)
                        if child_tag == 'headerReference':
                            r_id = child.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
                            header_type = child.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}type', 'default')
                            
                            if r_id and r_id in rels_manifest:
                                header_target = rels_manifest[r_id]['Target']
                                header = self._parse_header_footer_file(header_target, r_id, 'header', header_type, context, rels_manifest)
                                if header:
                                    headers.append(header)
                        
                        elif child_tag == 'footerReference':
                            r_id = child.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
                            footer_type = child.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}type', 'default')
                            
                            if r_id and r_id in rels_manifest:
                                footer_target = rels_manifest[r_id]['Target']
                                footer = self._parse_header_footer_file(footer_target, r_id, 'footer', footer_type, context, rels_manifest)
                                if footer:
                                    footers.append(footer)
            
            self.logger.info(f"Parsed {len(headers)} headers and {len(footers)} footers")
            
        except Exception as e:
            self.logger.error(f"Failed to parse headers/footers: {e}")
        
        return headers, footers
    
    def _parse_header_footer_file(self, target: str, rel_id: str, hf_type: str, hf_subtype: str, context: Dict[str, Any], rels_manifest: Dict[str, Dict[str, str]]) -> Optional[HeaderFooter]:
        """
        Parse a single header or footer XML file.
        
        Args:
            target: Target path from relationships
            rel_id: Relationship ID
            hf_type: 'header' or 'footer'
            hf_subtype: Header/footer type (default, first, even)
            context: Parsing context
            
        Returns:
            HeaderFooter model or None if parsing fails
        """
        try:
            # Construct full path to header/footer file
            hf_path = self.extraction_dir / "word" / target
            
            if not hf_path.exists():
                self.logger.warning(f"Header/footer file not found: {hf_path}")
                return None
            
            self.logger.debug(f"Parsing {hf_type} from: {hf_path}")
            
            # Parse the header/footer XML
            tree = ET.parse(str(hf_path))
            root = tree.getroot()
            
            # Parse paragraphs and fields
            paragraphs = []
            fields = []
            page_number_position = None
            
            from docxtox.doctools.xml_helpers import strip_namespace, find_element
            
            for elem in root.iter():
                tag = strip_namespace(elem.tag)
                
                if tag == 'p':
                    # Parse paragraph using existing component system
                    from .components import ParagraphComponent
                    para_component = ParagraphComponent(self.config)
                    para_component.parse(elem, context)
                    paragraph = self._component_to_paragraph(para_component, rels_manifest)
                    if paragraph.text.strip():
                        paragraphs.append(paragraph)
                
                elif tag == 'instrText':
                    # Field instruction text (e.g., "PAGE \\* MERGEFORMAT")
                    instruction = elem.text
                    if instruction:
                        # Parse field type from instruction
                        field_type = None
                        if 'PAGE' in instruction:
                            field_type = 'PAGE'
                            page_number_position = 'top' if hf_type == 'header' else 'bottom'
                        elif 'DATE' in instruction:
                            field_type = 'DATE'
                        elif 'PAGEREF' in instruction:
                            field_type = 'PAGEREF'
                        
                        # Check for MERGEFORMAT
                        format_type = 'MERGEFORMAT' if 'MERGEFORMAT' in instruction else None
                        
                        fields.append(FieldInstruction(
                            field_type=field_type,
                            instruction=instruction.strip(),
                            format=format_type
                        ))
            
            return HeaderFooter(
                type=hf_type,
                subtype=hf_subtype,
                rel_id=rel_id,
                paragraphs=paragraphs,
                fields=fields,
                page_number_position=page_number_position
            )
            
        except Exception as e:
            self.logger.error(f"Failed to parse {hf_type} file {target}: {e}")
            return None

    def to_json(self, document: Document, output_path: Optional[str] = None, indent: int = 2) -> str:
        """
        Convert document to JSON string, optimized for LLM token efficiency.
        Excludes None, False, and empty values to reduce token count.
        Includes schema definition at top level for LLM parsing.

        Args:
            document: Document model to convert
            output_path: Optional path to write JSON file
            indent: JSON indentation level (ignored if config.minify is True)

        Returns:
            JSON string representation
        """
        import json
        
        # Determine indentation based on config
        actual_indent = 0 if self.config and self.config.minify else indent
        
        # Dump to dict with None values excluded
        data_dict = document.model_dump(exclude_none=True)
        
        # Remove False values for LLM efficiency
        cleaned_data = self._remove_false_values(data_dict)
        
        # Ensure schema is always present and at the top
        if 'doc_schema' not in cleaned_data or not cleaned_data['doc_schema']:
            cleaned_data['doc_schema'] = document.doc_schema
        
        # Reorder to put schema first
        schema = cleaned_data.pop('doc_schema')
        final_data = {'schema': schema, **cleaned_data}
        
        # Convert to JSON
        json_str = json.dumps(final_data, indent=actual_indent, ensure_ascii=False)

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)

        return json_str

    def to_markdown(self, document: Document, output_path: Optional[str] = None) -> str:
        """
        Convert document to Markdown string with inline HTML tables.

        Args:
            document: Document model to convert
            output_path: Optional path to write Markdown file

        Returns:
            Markdown string representation
        """
        from docxtox.utils.markdown_converter import convert_to_markdown

        return convert_to_markdown(document, output_file=output_path)


def parse_docx(
    source: Union[str, Path],
    output_json: Optional[str] = None,
    config: Optional[ExtractionConfig] = None,
    images_output_dir: Optional[str] = None,
    tables_output_dir: Optional[str] = None,
    output_markdown: Optional[str] = None,
) -> Document:
    """
    Convenience function to parse a DOCX file or extracted DOCX directory using Composite pattern.

    Args:
        source: Path to a .docx file or an already extracted DOCX directory
        output_json: Optional path to write JSON output
        config: Extraction configuration (defaults to full extraction)
        images_output_dir: Optional path to directory for extracted images
        tables_output_dir: Optional path to directory for extracted table HTML files
        output_markdown: Optional path to write Markdown output

    Returns:
        Document model
        
    Raises:
        FileNotFoundError: If source path does not exist
        DocxParseError: If extraction or parsing fails
    """
    source_path = Path(source)
    if not source_path.exists():
        raise FileNotFoundError(f"Provided path does not exist: {source}")

    # Default images_output_dir next to output file when not explicitly provided
    effective_images_dir = images_output_dir
    if effective_images_dir is None:
        ref_output = output_markdown or output_json
        if ref_output:
            ref_path = Path(ref_output)
            effective_images_dir = str(ref_path.parent / f"{ref_path.stem}_images")

    if source_path.is_file() or str(source_path).lower().endswith(".docx"):
        with tempfile.TemporaryDirectory(prefix="docxtox_") as temp_dir:
            extracted_dir = extract_docx(str(source_path), temp_dir)
            if not extracted_dir:
                raise DocxParseError(f"Failed to extract DOCX archive: {source}")
            builder = DocumentBuilder(extracted_dir, config, effective_images_dir, tables_output_dir)
            document = builder.build()
            if output_json:
                builder.to_json(document, output_json)
            if output_markdown:
                builder.to_markdown(document, output_markdown)
            return document
    else:
        builder = DocumentBuilder(str(source_path), config, effective_images_dir, tables_output_dir)
        document = builder.build()
        if output_json:
            builder.to_json(document, output_json)
        if output_markdown:
            builder.to_markdown(document, output_markdown)
        return document

