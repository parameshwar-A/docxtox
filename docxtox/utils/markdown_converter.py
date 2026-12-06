"""Dedicated Markdown converter for parsed DOCX Document models."""

import os
import re
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from docxtox.logger_config import get_logger
from docxtox.parser.models import Document, Paragraph, Table, TextRun

FONT_SIZE_DISCLAIMER = (
    "Note: Custom font sizes on non-heading text are treated as normal text in "
    "Markdown output (known limitation; use JSON output to preserve exact font sizes)."
)


# OOXML highlight color names mapped to (background_css, contrasting_foreground_css)
_HIGHLIGHT_COLOR_MAP: Dict[str, Tuple[str, str]] = {
    "yellow": ("#fff3a8", "#000000"),
    "green": ("#a8f0a8", "#000000"),
    "cyan": ("#a8f0f0", "#000000"),
    "magenta": ("#f5a8f5", "#000000"),
    "blue": ("#0000ff", "#ffffff"),
    "red": ("#e53935", "#ffffff"),
    "darkblue": ("#00008b", "#ffffff"),
    "darkcyan": ("#008b8b", "#ffffff"),
    "darkgreen": ("#006400", "#ffffff"),
    "darkmagenta": ("#8b008b", "#ffffff"),
    "darkred": ("#8b0000", "#ffffff"),
    "darkyellow": ("#b59b00", "#000000"),
    "darkgray": ("#595959", "#ffffff"),
    "lightgray": ("#d3d3d3", "#000000"),
    "black": ("#000000", "#ffffff"),
    "white": ("#ffffff", "#000000"),
}

# Colors treated as default body text color (omitted so light/dark themes remain readable)
_DEFAULT_TEXT_COLORS = {"auto", "000000", "#000000", "000", "#000"}

# Regex to strip inline style="..." attributes from table tags for responsive Markdown rendering
_TABLE_TAG_STYLE_RE = re.compile(
    r'(<(?:table|thead|tbody|tfoot|tr|th|td)\b[^>]*?)\s+style="[^"]*"([^>]*>)',
    re.IGNORECASE,
)


def _normalize_hex_color(color: Optional[str]) -> Optional[str]:
    """Normalize a color string to a CSS color value, or return None if default/empty."""
    if not color:
        return None
    cleaned = color.strip()
    if not cleaned or cleaned.lower() in _DEFAULT_TEXT_COLORS:
        return None
    if re.fullmatch(r"[0-9a-fA-F]{6}", cleaned) or re.fullmatch(r"[0-9a-fA-F]{3}", cleaned):
        return f"#{cleaned}"
    return cleaned


def _resolve_highlight_colors(highlight: str) -> Tuple[str, str]:
    """Return (background_css, contrasting_foreground_css) for a highlight value."""
    key = highlight.strip().lower()
    if key in _HIGHLIGHT_COLOR_MAP:
        return _HIGHLIGHT_COLOR_MAP[key]

    bg = _normalize_hex_color(highlight) or highlight.strip()
    # Pick contrasting foreground based on relative luminance for hex colors
    hex_match = re.fullmatch(r"#([0-9a-fA-F]{6})", bg)
    if hex_match:
        h = hex_match.group(1)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        luminance = 0.299 * r + 0.587 * g + 0.114 * b
        fg = "#000000" if luminance >= 128 else "#ffffff"
        return (bg, fg)

    return (bg, "#000000")


def _slugify_heading(text: str) -> str:
    """Generate a GitHub/Markdown-compatible heading anchor slug."""
    slug = text.strip().lower()
    # Remove punctuation/special characters except word chars, spaces, and hyphens
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = slug.replace(" ", "-")
    return slug


def _clean_table_html(html_str: str) -> str:
    """Strip fixed inline styles from table elements so Markdown renderers use responsive CSS."""
    cleaned = html_str.strip()
    while True:
        updated = _TABLE_TAG_STYLE_RE.sub(r"\1\2", cleaned)
        if updated == cleaned:
            break
        cleaned = updated
    return cleaned


class MarkdownConverter:
    """Converts a parsed Document model into Markdown with inline HTML tables."""

    def __init__(self, table_as_code_block: bool = False):
        """
        Initialize the Markdown converter.

        Args:
            table_as_code_block: If True, wrap table HTML in ```html code blocks.
                If False (default), emit raw semantic <table> HTML so Markdown
                viewers render merged-cell tables directly.
        """
        self.table_as_code_block = table_as_code_block

    def convert(self, document: Document, output_file: Optional[str] = None) -> str:
        """
        Convert a Document model to a Markdown string.

        Args:
            document: Parsed Document model
            output_file: Optional path to write the Markdown file

        Returns:
            Markdown string representation of the document
        """
        blocks: List[str] = []
        bookmark_slug_map = self._build_bookmark_slug_map(document)
        output_base_dir = Path(output_file).resolve().parent if output_file else None
        get_logger("docx_parser").info(FONT_SIZE_DISCLAIMER)

        def _append_paragraph(para: Paragraph) -> None:
            toc_line = self._convert_toc_paragraph(para, bookmark_slug_map)
            if toc_line is not None:
                # Group consecutive TOC list items into a single compact list block
                if blocks and blocks[-1].lstrip().startswith("- ["):
                    blocks[-1] = f"{blocks[-1]}\n{toc_line}"
                else:
                    blocks.append(toc_line)
                return
            blocks.extend(self._convert_paragraph(para, bookmark_slug_map, output_base_dir))

        if document.body_order:
            for item_type, idx in document.body_order:
                if item_type == "paragraph" and 0 <= idx < len(document.paragraphs):
                    _append_paragraph(document.paragraphs[idx])
                elif item_type == "table" and 0 <= idx < len(document.tables):
                    table_md = self._convert_table(document.tables[idx])
                    if table_md:
                        blocks.append(table_md)
        else:
            for para in document.paragraphs:
                _append_paragraph(para)
            for table in document.tables:
                table_md = self._convert_table(table)
                if table_md:
                    blocks.append(table_md)

        markdown = "\n\n".join(blocks)

        if output_file:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(markdown)

        return markdown

    def _build_bookmark_slug_map(self, document: Document) -> Dict[str, str]:
        """Map Word bookmark names (e.g., _Toc...) to Markdown heading anchor slugs."""
        bookmark_map: Dict[str, str] = {}
        slug_counts: Dict[str, int] = {}

        for para in document.paragraphs:
            if not para.text.strip():
                continue
            heading_level = self._detect_heading_level(para)
            if not heading_level:
                continue

            base_slug = _slugify_heading(para.text)
            if not base_slug:
                continue

            count = slug_counts.get(base_slug, 0)
            slug = base_slug if count == 0 else f"{base_slug}-{count}"
            slug_counts[base_slug] = count + 1

            for bm in para.bookmarks:
                if bm.name:
                    bookmark_map[bm.name] = slug

        return bookmark_map

    def _convert_toc_paragraph(
        self, para: Paragraph, bookmark_slug_map: Dict[str, str]
    ) -> Optional[str]:
        """Convert a TOC-styled paragraph into a Markdown list item with a working heading anchor."""
        if not para.style:
            return None
        toc_match = re.fullmatch(r"TOC(\d+)", para.style.strip(), re.IGNORECASE)
        if not toc_match:
            return None

        raw_text = para.text.strip()
        if not raw_text:
            return None

        level = max(1, int(toc_match.group(1)))
        indent = "  " * (level - 1)

        # Strip trailing tab + page number (e.g. "1.\tCars\t1" -> "1.\tCars")
        display_text = raw_text
        if "\t" in display_text:
            parts = display_text.rsplit("\t", 1)
            if parts[1].strip().isdigit():
                display_text = parts[0].strip()
        # Normalize remaining tabs to spaces
        display_text = re.sub(r"\t+", " ", display_text).strip()

        # Resolve target slug from bookmark map, or fall back to slugifying the display text
        target_slug: Optional[str] = None
        for link in para.hyperlinks:
            if link.anchor and link.anchor in bookmark_slug_map:
                target_slug = bookmark_slug_map[link.anchor]
                break

        if not target_slug:
            # Strip optional leading section numbering (e.g. "1.1. Hatchback:" -> "Hatchback:")
            clean_title = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", display_text)
            target_slug = _slugify_heading(clean_title or display_text)

        if target_slug:
            return f"{indent}- [{display_text}](#{target_slug})"
        return f"{indent}- {display_text}"

    def _detect_heading_level(self, para: Paragraph) -> Optional[int]:
        """Detect heading level (1-6) from heading_level field or paragraph style."""
        level = para.heading_level
        if not level and para.style:
            style_lower = para.style.lower()
            if "heading" in style_lower:
                match = re.search(r"\d+", style_lower)
                if match:
                    level = int(match.group())
                else:
                    level = 1
            elif style_lower == "title":
                level = 1
            elif style_lower == "subtitle":
                level = 2
        if level:
            return max(1, min(6, level))
        return None

    def _convert_paragraph(
        self,
        para: Paragraph,
        bookmark_slug_map: Optional[Dict[str, str]] = None,
        output_base_dir: Optional[Path] = None,
    ) -> List[str]:
        """Convert a single Paragraph into one or more Markdown blocks."""
        blocks: List[str] = []
        slug_map = bookmark_slug_map or {}

        # 1. Text / Heading content
        if para.text.strip():
            heading_level = self._detect_heading_level(para)
            if heading_level:
                heading_text = self._apply_hyperlinks(para.text.strip(), para, slug_map)
                blocks.append(f"{'#' * heading_level} {heading_text}")
            else:
                formatted = self._format_runs(para)
                formatted = self._apply_hyperlinks(formatted, para, slug_map)
                if formatted.strip():
                    blocks.append(formatted)

        # 2. Embedded images
        tmp_dir = tempfile.gettempdir()
        for img in para.images:
            img_path = None
            is_temp_extract = (
                bool(img.extracted_path)
                and bool(img.original_path)
                and img.extracted_path.startswith(tmp_dir)
                and img.extracted_path.endswith(img.original_path)
            )
            if img.extracted_path and not is_temp_extract and Path(img.extracted_path).exists():
                resolved_img = Path(img.extracted_path).resolve()
                if output_base_dir is not None:
                    try:
                        img_path = os.path.relpath(resolved_img, output_base_dir).replace("\\", "/")
                    except ValueError:
                        img_path = str(resolved_img)
                else:
                    img_path = img.extracted_path
            elif img.original_path:
                img_path = img.original_path
            elif img.extracted_path:
                img_path = img.extracted_path

            if img_path:
                alt_text = img.alt_text or ""
                blocks.append(f"![{alt_text}]({img_path})")

        # 3. Page / section breaks
        if para.breaks:
            blocks.append("---")

        return blocks

    def _resolve_run_style(
        self, run: TextRun, defaults: Dict[str, object]
    ) -> Tuple[bool, bool, bool, bool, Optional[str], Optional[str]]:
        """Resolve effective formatting tuple for a run, merging paragraph defaults."""
        bold = bool(run.bold or defaults.get("bold", False))
        italic = bool(run.italic or defaults.get("italic", False))
        underline = bool(run.underline or defaults.get("underline", False))
        strike = bool(run.strike or defaults.get("strike", False))
        highlight = run.highlight or (
            str(defaults["highlight"]) if defaults.get("highlight") else None
        )
        raw_color = run.color or (
            str(defaults["color"]) if defaults.get("color") else None
        )
        color = _normalize_hex_color(raw_color)
        return (bold, italic, underline, strike, highlight, color)

    def _format_runs(self, para: Paragraph) -> str:
        """Format paragraph runs into Markdown + renderable inline HTML."""
        if not para.runs:
            return para.text

        defaults = para.default_run_formatting or {}

        # Coalesce consecutive runs sharing identical effective formatting
        grouped: List[Tuple[str, Tuple[bool, bool, bool, bool, Optional[str], Optional[str]]]] = []
        for run in para.runs:
            if not run.text:
                continue
            style_key = self._resolve_run_style(run, defaults)
            if grouped and grouped[-1][1] == style_key:
                grouped[-1] = (grouped[-1][0] + run.text, style_key)
            else:
                grouped.append((run.text, style_key))

        parts: List[str] = []
        for text, (bold, italic, underline, strike, highlight, color) in grouped:
            parts.append(
                self._format_segment(text, bold, italic, underline, strike, highlight, color)
            )
        return "".join(parts)

    def _format_segment(
        self,
        text: str,
        bold: bool,
        italic: bool,
        underline: bool,
        strike: bool,
        highlight: Optional[str],
        color: Optional[str],
    ) -> str:
        """Apply Markdown and renderable HTML formatting to a single text segment."""
        if not text.strip():
            return text

        has_any = bold or italic or underline or strike or highlight or color
        if not has_any:
            return text

        # Keep leading/trailing whitespace outside formatting markers
        leading = text[: len(text) - len(text.lstrip())]
        trailing = text[len(text.rstrip()) :]
        core = text.strip()

        if bold and italic:
            core = f"***{core}***"
        elif bold:
            core = f"**{core}**"
        elif italic:
            core = f"*{core}*"

        if strike:
            core = f"~~{core}~~"

        if underline:
            core = f"<ins>{core}</ins>"

        if highlight:
            bg, default_fg = _resolve_highlight_colors(highlight)
            fg = color or default_fg
            core = f'<span style="background-color: {bg}; color: {fg};">{core}</span>'
        elif color:
            core = f'<span style="color: {color};">{core}</span>'

        return f"{leading}{core}{trailing}"

    def _apply_hyperlinks(
        self,
        text: str,
        para: Paragraph,
        bookmark_slug_map: Optional[Dict[str, str]] = None,
    ) -> str:
        """Replace hyperlink display text with Markdown links where target/anchor exists."""
        result = text
        slug_map = bookmark_slug_map or {}
        for link in para.hyperlinks:
            if not link.text:
                continue
            if link.target:
                href = link.target
            elif link.anchor:
                resolved_anchor = slug_map.get(link.anchor, link.anchor)
                href = f"#{resolved_anchor}"
            else:
                continue
            if link.text in result and f"[{link.text}]({href})" not in result:
                result = result.replace(link.text, f"[{link.text}]({href})", 1)
        return result

    def _convert_table(self, table: Table) -> Optional[str]:
        """Retrieve and format a table's HTML for embedding in Markdown."""
        raw_html = table.html_content
        if not raw_html and table.html_path:
            html_file = Path(table.html_path)
            if html_file.exists():
                raw_html = html_file.read_text(encoding="utf-8")

        if not raw_html:
            return None

        clean_html = _clean_table_html(raw_html)
        if self.table_as_code_block:
            return f"```html\n{clean_html}\n```"
        return clean_html


def convert_to_markdown(
    document: Document,
    output_file: Optional[str] = None,
    table_as_code_block: bool = False,
) -> str:
    """
    Convert a parsed Document model to Markdown.

    Args:
        document: Parsed Document model
        output_file: Optional path to write Markdown file
        table_as_code_block: If True, wrap table HTML in ```html fenced blocks

    Returns:
        Markdown string
    """
    converter = MarkdownConverter(table_as_code_block=table_as_code_block)
    return converter.convert(document, output_file=output_file)
