# DOCX Parser

A powerful Python-based DOCX parser that extracts structured content from Word documents and provides simple utilities for common extraction tasks.

## Features

### Main Parser (`main.py`)
- **Full Document Structure Extraction**: Parse DOCX files into structured JSON
- **Text Extraction**: Paragraphs, runs, and text content
- **Formatting Preservation**: Bold, italic, underline, strikethrough, highlights, fonts, sizes, colors
- **Image Extraction**: Extract embedded images with metadata
- **Table Extraction**: Convert tables to HTML with proper structure
- **Hyperlink Support**: Extract and preserve hyperlinks
- **Heading Detection**: Identify document headings by level or style
- **TOC Extraction**: Extract table of contents with bookmark references
- **Bookmark Support**: Extract document bookmarks
- **Break Detection**: Identify page, column, and section breaks
- **Header/Footer Extraction**: Extract document headers and footers with field instructions
- **Configurable Output**: Multiple extraction modes and profiles
- **Minification**: Optional JSON and HTML minification for reduced size

### Utility Tool (`docx_util.py`)
- **Simple Text Extraction**: Extract plain text without JSON overhead
- **Markdown Export**: Convert documents to Markdown format
- **Interactive Heading Extraction**: Select and extract content under specific headings
- **All Headings Extraction**: Extract all headings with proper indentation
- **TOC Extraction**: Extract table of contents in multiple formats
- **Interactive Table Extraction**: Select and extract specific tables
- **Header/Footer Extraction**: Extract headers and footers with field instructions
- **Smart Input Handling**: Accepts both DOCX and JSON files (no re-extraction)

## Installation

```bash
# Using uv
uv sync

# Using pip
pip install -r requirements.txt
```

## Main Parser Usage

### CLI Examples

#### Basic Extraction
```bash
# Extract DOCX to JSON
uv run python main.py document.docx --json output.json

# Extract with custom output directory
uv run python main.py document.docx output_dir --json output.json

# Extract only (no JSON parsing)
uv run python main.py document.docx --extract-only
```

#### Image Extraction
```bash
# Extract images to specific directory
uv run python main.py document.docx --images-dir extracted_images --json output.json
```

#### Table Extraction
```bash
# Extract tables as HTML files
uv run python main.py document.docx --tables-dir extracted_tables --json output.json
```

#### Extraction Modes
```bash
# Text only mode
uv run python main.py document.docx --mode text_only --json output.json

# Images only mode
uv run python main.py document.docx --mode images_only --json output.json

# Tables only mode
uv run python main.py document.docx --mode tables_only --json output.json

# Text and images mode
uv run python main.py document.docx --mode text_images --json output.json

# Text and tables mode
uv run python main.py document.docx --mode text_tables --json output.json

# Full mode (default)
uv run python main.py document.docx --mode full --json output.json
```

#### Predefined Profiles
```bash
# Minimal profile
uv run python main.py document.docx --profile minimal --json output.json

# Standard profile
uv run python main.py document.docx --profile standard --json output.json

# Rich profile
uv run python main.py document.docx --profile rich --json output.json
```

#### Configuration File
```bash
# Use YAML configuration file
uv run python main.py document.docx --config docx_parser_config.yaml --json output.json
```

#### Additional Options
```bash
# Include metadata
uv run python main.py document.docx --include-metadata --json output.json

# Include styles
uv run python main.py document.docx --include-styles --json output.json

# Exclude formatting
uv run python main.py document.docx --no-formatting --json output.json

# Exclude hyperlinks
uv run python main.py document.docx --no-hyperlinks --json output.json

# Minify output
uv run python main.py document.docx --minify --json output.json

# Debug mode
uv run python main.py document.docx --debug --json output.json
```

### Programmatic Usage

```python
from parser import parse_docx
from config import ExtractionConfig, ExtractionMode

# Basic parsing
document = parse_docx("extracted_docx")

# With configuration
config = ExtractionConfig(mode=ExtractionMode.FULL)
document = parse_docx("extracted_docx", config=config)

# With image and table extraction
document = parse_docx(
    extraction_dir="extracted_docx",
    output_json="output.json",
    config=config,
    images_output_dir="extracted_images",
    tables_output_dir="extracted_tables"
)

# Access parsed content
print(f"Paragraphs: {len(document.paragraphs)}")
print(f"Tables: {len(document.tables)}")
print(f"TOC items: {len(document.toc)}")

for para in document.paragraphs:
    print(f"Text: {para.text}")
    print(f"Heading level: {para.heading_level}")
    print(f"Images: {len(para.images)}")
    print(f"Hyperlinks: {len(para.hyperlinks)}")
```

## Utility Tool Usage

### CLI Examples

#### Text Extraction
```bash
# Extract plain text from DOCX (auto-parses first)
uv run python docx_util.py document.docx text --output output.txt

# Extract plain text from JSON (no re-extraction)
uv run python docx_util.py document.json text --output output.txt

# Print to console
uv run python docx_util.py document.docx text
```

#### Markdown Export
```bash
# Extract as Markdown from DOCX
uv run python docx_util.py document.docx markdown --output output.md

# Extract as Markdown from JSON
uv run python docx_util.py document.json markdown --output output.md

# Print to console
uv run python docx_util.py document.docx markdown
```

#### Interactive Heading Extraction
```bash
# Extract all headings
uv run python docx_util.py document.docx heading --all --output headings.txt

# Interactive heading selection
uv run python docx_util.py document.docx heading --output section.txt

# Shows menu:
# Found 5 headings:
# 1. H1: Introduction
# 2.   H2: Background
# 3.   H2: Methods
# 4. H1: Results
# 5. H1: Conclusion
# Select heading by index:
# > 2

# Direct heading selection by index
uv run python docx_util.py document.docx heading --index 3 --output section.txt
```

#### TOC Extraction
```bash
# Extract TOC as plain text
uv run python docx_util.py document.docx toc --format text --output toc.txt

# Extract TOC as Markdown
uv run python docx_util.py document.docx toc --format markdown --output toc.md

# Print to console
uv run python docx_util.py document.docx toc
```

#### Interactive Table Extraction
```bash
# Interactive table selection
uv run python docx_util.py document.docx table --output table.html

# Shows menu:
# Found 3 tables:
# 1. Table 1 (4x3) - Style: LightGrid
# 2. Table 2 (6x2) - Style: MediumShading
# 3. Table 3 (3x3) - Style: Default
# Select table by index:
# > 1

# Direct table selection by index
uv run python docx_util.py document.docx table --index 2 --output table.html
```

#### Header/Footer Extraction
```bash
# Extract all headers and footers
uv run python docx_util.py document.docx header-footer --all --output headers_footers.txt

# Extract only headers
uv run python docx_util.py document.docx header-footer --type header --all --output headers.txt

# Extract only footers
uv run python docx_util.py document.docx header-footer --type footer --all --output footers.txt

# Interactive header selection
uv run python docx_util.py document.docx header-footer --type header --output header.txt

# Shows menu:
# Found 2 headers:
# 1. Header (default) - 2 paragraphs, 1 fields
#    Page number position: top
# 2. Header (first) - 1 paragraphs, 1 fields
# Select header by index:
# > 1

# Direct header selection by index
uv run python docx_util.py document.docx header-footer --type header --index 1 --output header.txt

# Direct footer selection by index
uv run python docx_util.py document.docx header-footer --type footer --index 1 --output footer.txt
```

### Programmatic Usage

```python
from utils import (
    load_document,
    extract_text,
    extract_markdown,
    list_headings,
    extract_heading_by_index,
    extract_all_headings,
    extract_toc_text,
    extract_toc_markdown,
    list_tables,
    extract_table_by_index,
    list_headers_footers,
    extract_header_footer_by_index,
    extract_all_headers_footers,
    extract_all_headers,
    extract_all_footers
)

# Load document (handles both JSON and DOCX)
document = load_document("document.docx")  # or "document.json"

# Extract text
text = extract_text(document, output_file="output.txt")
print(text)

# Extract markdown
markdown = extract_markdown(document, output_file="output.md")
print(markdown)

# List headings
headings = list_headings(document)
for heading in headings:
    print(f"{heading['index']}. H{heading['level']}: {heading['text']}")

# Extract all headings
all_headings = extract_all_headings(document, output_file="headings.txt")
print(all_headings)

# Extract content under specific heading
content = extract_heading_by_index(document, heading_index=1, output_file="section.txt")
print(content)

# Extract TOC
toc_text = extract_toc_text(document, output_file="toc.txt")
toc_md = extract_toc_markdown(document, output_file="toc.md")

# List tables
tables = list_tables(document)
for table in tables:
    print(f"{table['index']}. Table {table['table_number']} ({table['rows_count']}x{table['columns_count']})")

# Extract specific table
table_html = extract_table_by_index(document, table_index=1, output_file="table.html")

# List headers and footers
hf_list = list_headers_footers(document)
print(f"Headers: {len(hf_list['headers'])}")
print(f"Footers: {len(hf_list['footers'])}")

# Extract all headers and footers
all_hf = extract_all_headers_footers(document, output_file="all_hf.txt")
print(all_hf)

# Extract only headers
all_headers = extract_all_headers(document, output_file="headers.txt")
print(all_headers)

# Extract only footers
all_footers = extract_all_footers(document, output_file="footers.txt")
print(all_footers)

# Extract specific header
header = extract_header_footer_by_index(document, hf_type="header", index=1, output_file="header.txt")
print(header)

# Extract specific footer
footer = extract_header_footer_by_index(document, hf_type="footer", index=1, output_file="footer.txt")
print(footer)
```

## Configuration

### YAML Configuration File

Create a `docx_parser_config.yaml` file:

```yaml
# Extraction mode: text_only, images_only, tables_only, text_images, text_tables, full, custom
mode: full

# Custom elements to extract (only used when mode is 'custom')
custom_elements: []

# Include document metadata in output
include_metadata: false

# Include style information in output
include_styles: false

# Include hyperlink information
include_hyperlinks: true

# Include text formatting (bold, italic, underline, font, size, color)
include_formatting: true

include_highlight: true

include_strike: true

# Minify JSON and HTML output to reduce size and bandwidth
minify: false
```

## JSON Output Structure

The parser generates structured JSON with the following structure:

```json
{
  "schema": {
    "version": "1.0",
    "description": "DOCX Parser Schema - Field definitions for LLM consumption",
    "fields": { ... }
  },
  "paragraphs": [
    {
      "text": "Full text content",
      "runs": [
        {
          "text": "Text segment",
          "bold": false,
          "italic": false,
          "underline": false,
          "strike": false,
          "highlight": null,
          "font_name": null,
          "font_size": null,
          "color": null
        }
      ],
      "images": [
        {
          "rel_id": "rId5",
          "original_path": "word/media/image1.png",
          "extracted_path": "extracted_images/image1.png",
          "width": 5000000,
          "height": 3000000,
          "alt_text": "Description",
          "wrap_mode": "inline"
        }
      ],
      "alignment": "left",
      "style": "Normal",
      "heading_level": 1,
      "hyperlinks": [
        {
          "text": "Link text",
          "target": "https://example.com",
          "anchor": null
        }
      ],
      "bookmarks": [
        {
          "id": "_Toc123456",
          "name": "Introduction"
        }
      ],
      "breaks": [
        {
          "break_type": "page"
        }
      ]
    }
  ],
  "tables": [
    {
      "table_number": 1,
      "html_path": "extracted_tables/table_1.html",
      "rows_count": 4,
      "columns_count": 3,
      "style": "LightGrid"
    }
  ],
  "toc": [
    {
      "text": "Introduction",
      "level": 1,
      "target_bookmark": "_Toc123456"
    }
  ],
  "headers": [
    {
      "type": "header",
      "subtype": "default",
      "rel_id": "rId6",
      "paragraphs": [
        {
          "text": "Header text",
          "style": "Header"
        }
      ],
      "fields": [
        {
          "field_type": "PAGE",
          "instruction": "PAGE   \\* MERGEFORMAT",
          "format": "MERGEFORMAT"
        }
      ],
      "page_number_position": "top"
    }
  ],
  "footers": [
    {
      "type": "footer",
      "subtype": "default",
      "rel_id": "rId7",
      "paragraphs": [
        {
          "text": "Footer text",
          "style": "Footer"
        }
      ],
      "fields": [
        {
          "field_type": "PAGE",
          "instruction": "PAGE   \\* MERGEFORMAT",
          "format": "MERGEFORMAT"
        }
      ],
      "page_number_position": "bottom"
    }
  ],
  "metadata": {
    "title": "Document Title",
    "author": "Author Name",
    "created": "2024-01-01T00:00:00Z"
  }
}
```

## Architecture

The project uses a composite design pattern for recursive parsing of DOCX XML structures:

- **Parser Engine** (`parser/core.py`): Main orchestration using Composite pattern
- **Component System** (`parser/components.py`): Recursive parsing components for different element types
- **Data Models** (`parser/models.py`): Pydantic models for type-safe JSON output
- **Configuration** (`config/extraction.py`): Configurable extraction behavior
- **Utilities** (`utils/`): Simple extraction functions for common tasks

## Design Patterns

- **Composite Pattern**: Recursive parsing of nested DOCX XML structures
- **Builder Pattern**: DocumentBuilder constructs complex Document objects
- **Strategy Pattern**: ExtractionMode defines extraction strategies

## License

MIT License