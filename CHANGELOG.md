# Changelog

All notable changes to `docxtox` will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.1] - 2026-12-06

### Fixed
- **Automatic Lazy Image Extraction**: When writing `--markdown` or `--json` output without specifying `--images-dir`, embedded images are now lazily extracted into `<output_stem>_images/` next to the output file (only created if the document contains images). When `--images-dir` is explicitly provided, that directory is used as before.
- **Relative Image Links in Markdown**: `MarkdownConverter` now resolves extracted image paths relative to the output `.md` file directory (e.g. `![](output_images/image1.png)` or `![](../custom_assets/image1.png)`) so images render directly in Markdown viewers.
- **Utility CLI Image Extraction**: `docxtox-util <file.docx> markdown --output <out.md>` now also auto-extracts embedded images into `<out_stem>_images/`.

## [0.2.0] - 2026-12-06

### Added
- **Dedicated Markdown Converter** (`docxtox.utils.markdown_converter`): Added `MarkdownConverter` and `convert_to_markdown()` exported from `docxtox` and `docxtox.utils`.
- **CLI & Parser Markdown Support**:
  - Added `--markdown` / `-m` flag to `docxtox-parse` (works standalone or alongside `--json`).
  - Added `output_markdown` parameter to `parse_docx()` and `to_markdown()` to `DocumentBuilder`.
- **Inline HTML Tables in Markdown**: Tables (including merged cells with `rowspan`/`colspan`) are embedded inline at their exact document positions as clean semantic `<table>` HTML, with an optional `table_as_code_block=True` mode for fenced ```` ```html ```` blocks.
- **Rich Per-Run Formatting in Markdown**: Supports bold (`**...**`), italic (`*...*`), bold+italic (`***...***`), strikethrough (`~~...~~`), underline (`<ins>...</ins>`), highlights (`<span style="background-color: ...; color: ...;">` with contrasting foreground), and non-default font colors (`<span style="color: #...;">`), with `default_run_formatting` resolution and adjacent run coalescing.
- **Active TOC & Internal Heading Links**: Rewrites Word `_Toc...` and heading bookmark anchors into working Markdown heading slugs (with duplicate heading deduplication) and formats TOC entries as nested Markdown lists.
- **Images, Hyperlinks, and Breaks**: Preserves hyperlinks, embedded images, and page/section breaks (`---`) in Markdown output.
- **Regression Test Suite**: Added comprehensive unit and CLI tests in `tests/test_markdown.py`.

### Changed
- Updated `extract_markdown()` (and `docxtox-util <file> markdown`) to use the new `MarkdownConverter`.
- Kept JSON output 100% backward-compatible (`Table.html_content` and `Document.body_order` are excluded from JSON serialization).

### Known Limitations
- Custom font sizes on non-heading text are treated as normal body text in Markdown output (a disclaimer is displayed during conversion and documented in `README.md`; use `--json` to preserve exact font sizes).

## [0.1.0] - 2026-09-13

### Added
- Initial PyPI release of `docxtox`.
- Full DOCX XML parser (`docxtox-parse` and `parse_docx`) producing LLM-friendly Pydantic-backed JSON with schema, paragraphs, formatted runs, images, HTML tables (with merged cells), hyperlinks, headings, TOC, bookmarks, breaks, headers/footers, and metadata.
- Configurable extraction modes (`text_only`, `images_only`, `tables_only`, `text_images`, `text_tables`, `full`, `custom`), profiles (`minimal`, `standard`, `rich`), YAML config support, and minification.
- Utility CLI (`docxtox-util`) and Python helpers for plain text, markdown, headings, TOC, tables, and headers/footers from either `.docx` or `.json` inputs.

