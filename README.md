# Docxtox

A powerful Python-based DOCX parser that extracts structured content from Word documents and provides simple utilities for common extraction tasks.

## Features

### Main Parser (`docxtox-parse`)
- **Full Document Structure Extraction**: Parse DOCX files into structured JSON or Markdown
- **Markdown Export**: Convert DOCX directly to Markdown (`--markdown` / `-m`) with per-run formatting (bold, italic, underline, strikethrough, highlights, colors), headings, hyperlinks (with active TOC heading anchors), images, breaks, and inline HTML `<table>` blocks for merged-cell tables
  > **Note (Known Limitation):** Custom font sizes on non-heading text are not rendered at larger/smaller sizes in Markdown and are treated as normal body text. This font-size data loss in Markdown is intentional; use the JSON output (`--json`) if exact font sizes are required.
- **Text Extraction**: Paragraphs, runs, and text content
- **Formatting Preservation**: Bold, italic, underline, strikethrough, highlights, fonts, sizes, colors
- **Image Extraction**: Extract embedded images with metadata (automatically extracted lazily to `<output_stem>_images/` when `--markdown` or `--json` is used without `--images-dir`, or to `--images-dir` when specified)
- **Table Extraction**: Convert tables to HTML with proper structure
- **Hyperlink Support**: Extract and preserve hyperlinks
- **Heading Detection**: Identify document headings by level or style
- **TOC Extraction**: Extract table of contents with bookmark references
- **Bookmark Support**: Extract document bookmarks
- **Break Detection**: Identify page, column, and section breaks
- **Header/Footer Extraction**: Extract document headers and footers with field instructions
- **Configurable Output**: Multiple extraction modes and profiles
- **Minification**: Optional JSON and HTML minification for reduced size

### Utility Tool (`docxtox-util`)
- **Simple Text Extraction**: Extract plain text without JSON overhead
- **Markdown Export**: Convert documents to Markdown format
- **Interactive Heading Extraction**: Select and extract content under specific headings
- **All Headings Extraction**: Extract all headings with proper indentation
- **TOC Extraction**: Extract table of contents in multiple formats
- **Interactive Table Extraction**: Select and extract specific tables
- **Header/Footer Extraction**: Extract headers and footers with field instructions
- **Smart Input Handling**: Accepts both DOCX and JSON files (no re-extraction)

## Installation

### Install from source
```bash
# Clone the repository
git clone https://github.com/parameshwar-A/docxtox.git
cd docxtox

# Install using uv
uv sync

# Or install using pip
pip install -e .
```

### Install as package
```bash
pip install docxtox
```

## Usage

### CLI Tools

#### Running the CLI Tools

You have three options to run the CLI tools:

**Option 1: Using uv run (recommended for development)**
```bash
uv run docxtox-parse document.docx --json output.json
uv run docxtox-util document.docx text
```

**Option 2: Activate virtual environment first**
```bash
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
docxtox-parse document.docx --json output.json
docxtox-util document.docx text
```

**Option 3: Install globally**
```bash
pip install -e .
docxtox-parse document.docx --json output.json
docxtox-util document.docx text
```

#### Main Parser (`docxtox-parse`)
```bash
# Extract DOCX to JSON
docxtox-parse document.docx --json output.json

# Extract DOCX to Markdown (with inline HTML tables)
docxtox-parse document.docx --markdown output.md

# Extract DOCX to both JSON and Markdown in one run
docxtox-parse document.docx --json output.json --markdown output.md

# Extract with custom output directory
docxtox-parse document.docx output_dir --json output.json

# Extract only (no JSON parsing)
docxtox-parse document.docx --extract-only

# Image extraction
docxtox-parse document.docx --images-dir extracted_images --json output.json

# Table extraction
docxtox-parse document.docx --tables-dir extracted_tables --json output.json

# Extraction modes
docxtox-parse document.docx --mode text_only --json output.json
docxtox-parse document.docx --mode images_only --json output.json
docxtox-parse document.docx --mode tables_only --json output.json
docxtox-parse document.docx --mode text_images --json output.json
docxtox-parse document.docx --mode text_tables --json output.json
docxtox-parse document.docx --mode full --json output.json

# Predefined profiles
docxtox-parse document.docx --profile minimal --json output.json
docxtox-parse document.docx --profile standard --json output.json
docxtox-parse document.docx --profile rich --json output.json

# Additional options
docxtox-parse document.docx --include-metadata --json output.json
docxtox-parse document.docx --include-styles --json output.json
docxtox-parse document.docx --no-formatting --json output.json
docxtox-parse document.docx --no-hyperlinks --json output.json
docxtox-parse document.docx --minify --json output.json
docxtox-parse document.docx --debug --json output.json
```

#### Utility Tool (`docxtox-util`)
```bash
# Extract plain text from DOCX
docxtox-util document.docx text --output output.txt

# Extract plain text from JSON (no re-extraction)
docxtox-util document.json text --output output.txt

# Extract as Markdown
docxtox-util document.docx markdown --output output.md

# Extract all headings
docxtox-util document.docx heading --all --output headings.txt

# Interactive heading selection
docxtox-util document.docx heading --output section.txt

# Extract TOC
docxtox-util document.docx toc --format markdown --output toc.md

# Interactive table selection
docxtox-util document.docx table --output table.html

# Extract all headers and footers
docxtox-util document.docx header-footer --all --output headers_footers.txt

# Extract only headers
docxtox-util document.docx header-footer --type header --all --output headers.txt

# Extract only footers
docxtox-util document.docx header-footer --type footer --all --output footers.txt

# Interactive header selection
docxtox-util document.docx header-footer --type header --output header.txt

# Extract specific footer by index
docxtox-util document.docx header-footer --type footer --index 1 --output footer.txt
```

### Python Module Usage

```python
from docxtox import parse_docx, ExtractionConfig, ExtractionMode

# Basic parsing (accepts .docx file path directly or an extracted directory)
document = parse_docx("document.docx")

# With configuration
config = ExtractionConfig(mode=ExtractionMode.FULL)
document = parse_docx("document.docx", config=config)

# With image, table extraction, JSON, and Markdown output
document = parse_docx(
    source="document.docx",
    output_json="output.json",
    output_markdown="output.md",
    config=config,
    images_output_dir="extracted_images",
    tables_output_dir="extracted_tables"
)

# Access parsed content
print(f"Paragraphs: {len(document.paragraphs)}")
print(f"Tables: {len(document.tables)}")
print(f"TOC items: {len(document.toc)}")
print(f"Headers: {len(document.headers)}")
print(f"Footers: {len(document.footers)}")

for para in document.paragraphs:
    print(f"Text: {para.text}")
    print(f"Heading level: {para.heading_level}")
    print(f"Images: {len(para.images)}")
    print(f"Hyperlinks: {len(para.hyperlinks)}")
```

### Utility Functions

```python
from docxtox import (
    load_document,
    extract_text,
    extract_markdown,
    convert_to_markdown,
    MarkdownConverter,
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

# Extract markdown (inline HTML tables by default; set table_as_code_block=True for ```html blocks)
markdown = extract_markdown(document, output_file="output.md")
markdown_code_tables = convert_to_markdown(document, output_file="output_code.md", table_as_code_block=True)

# List headings
headings = list_headings(document)
for heading in headings:
    print(f"{heading['index']}. H{heading['level']}: {heading['text']}")

# Extract all headings
all_headings = extract_all_headings(document, output_file="headings.txt")

# Extract content under specific heading
content = extract_heading_by_index(document, heading_index=1, output_file="section.txt")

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

# Extract only headers
all_headers = extract_all_headers(document, output_file="headers.txt")

# Extract only footers
all_footers = extract_all_footers(document, output_file="footers.txt")

# Extract specific header
header = extract_header_footer_by_index(document, hf_type="header", index=1, output_file="header.txt")

# Extract specific footer
footer = extract_header_footer_by_index(document, hf_type="footer", index=1, output_file="footer.txt")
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