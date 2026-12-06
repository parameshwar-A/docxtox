"""Tests for Markdown conversion, CLI integration, and JSON backward compatibility."""

import json
import sys
import tempfile
from pathlib import Path

from docxtox import (
    MarkdownConverter,
    convert_to_markdown,
    extract_markdown,
    load_document,
    parse_docx,
)
from docxtox.cli.parse import main as parse_main
from docxtox.cli.util import main as util_main
from docxtox.parser.models import (
    Bookmark,
    BreakItem,
    Document,
    Hyperlink,
    Image,
    Paragraph,
    Table,
    TextRun,
)


def test_formatted_text_markdown(sample_docs_dir):
    """Test bold, italic, underline, strike, color, and highlight conversion."""
    doc = parse_docx(sample_docs_dir / "formatted_text.docx")
    md = convert_to_markdown(doc)

    assert "**Text that is bold**" in md
    assert "*Text that is italic*" in md
    assert "<ins>Text that is underlined</ins>" in md
    assert '<span style="color: #FF0000;">Text that is red in color</span>' in md
    assert (
        '<span style="background-color: #fff3a8; color: #000000;">Text that is highlighted</span>'
        in md
    )
    assert "~~Text that is strikethrough~~" in md


def test_formatted_headings_and_no_default_black_span(sample_docs_dir):
    """Test headings and ensure default black text color is not wrapped in a span."""
    doc = parse_docx(sample_docs_dir / "formatted_headings.docx")
    md = convert_to_markdown(doc)

    assert "# What is Lorem Ipsum?" in md
    assert "**Lorem Ipsum**" in md
    assert "#000000" not in md


def test_merged_table_inline_html(sample_docs_dir):
    """Test merged-cell tables render as clean semantic inline <table> HTML by default."""
    doc = parse_docx(sample_docs_dir / "table_merged.docx")
    md = convert_to_markdown(doc)

    assert "<table>" in md
    assert "</table>" in md
    assert 'rowspan="2"' in md
    assert 'colspan="2"' in md
    # Inline style attributes should be stripped for responsive Markdown rendering
    assert 'style="border' not in md
    assert "```html" not in md


def test_table_as_code_block_option(sample_docs_dir):
    """Test optional fenced html code block mode for tables."""
    doc = parse_docx(sample_docs_dir / "table_merged.docx")
    md = convert_to_markdown(doc, table_as_code_block=True)

    assert "```html\n<table>" in md
    assert "</table>\n```" in md


def test_body_order_interleaves_paragraphs_and_tables():
    """Test that tables are emitted at their exact inline positions between paragraphs."""
    doc = Document(
        paragraphs=[
            Paragraph(text="Before table", runs=[TextRun(text="Before table")]),
            Paragraph(text="After table", runs=[TextRun(text="After table")]),
        ],
        tables=[
            Table(
                table_number=1,
                html_path="",
                html_content="<table><tr><td>Cell</td></tr></table>",
                rows_count=1,
                columns_count=1,
            )
        ],
        body_order=[("paragraph", 0), ("table", 0), ("paragraph", 1)],
    )

    md = convert_to_markdown(doc)
    before_pos = md.index("Before table")
    table_pos = md.index("<table>")
    after_pos = md.index("After table")
    assert before_pos < table_pos < after_pos


def test_breaks_images_and_hyperlinks(sample_docs_dir):
    """Test page/section breaks, images, and hyperlinks in Markdown output."""
    breaks_doc = parse_docx(sample_docs_dir / "breaks.docx")
    breaks_md = convert_to_markdown(breaks_doc)
    assert "\n\n---\n\n" in breaks_md

    img_doc = parse_docx(sample_docs_dir / "Image_with_paragraph.docx")
    img_md = convert_to_markdown(img_doc)
    assert "![](word/media/image1.png)" in img_md

    link_doc = Document(
        paragraphs=[
            Paragraph(
                text="Visit Example and see Section 1.",
                runs=[TextRun(text="Visit Example and see Section 1.")],
                hyperlinks=[
                    Hyperlink(text="Example", target="https://example.com"),
                    Hyperlink(text="Section 1", anchor="sec1"),
                ],
            )
        ]
    )
    link_md = convert_to_markdown(link_doc)
    assert "[Example](https://example.com)" in link_md
    assert "[Section 1](#sec1)" in link_md


def test_default_run_formatting_and_coalescing():
    """Test hoisted default_run_formatting and adjacent run coalescing."""
    doc = Document(
        paragraphs=[
            Paragraph(
                text="Hello world",
                runs=[TextRun(text="Hello "), TextRun(text="world")],
                default_run_formatting={"bold": True, "italic": True},
            )
        ]
    )
    md = convert_to_markdown(doc)
    assert md == "***Hello world***"


def test_json_output_unchanged_and_json_to_markdown(sample_docs_dir):
    """Ensure JSON output excludes internal fields and JSON->Markdown reads table HTML from html_path."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        json_file = tmp_path / "out.json"
        tables_dir = tmp_path / "tables"

        parse_docx(
            sample_docs_dir / "table_merged.docx",
            output_json=str(json_file),
            tables_output_dir=str(tables_dir),
        )

        data = json.loads(json_file.read_text(encoding="utf-8"))
        assert "body_order" not in data
        assert "tables" in data and len(data["tables"]) == 1
        assert "html_content" not in data["tables"][0]
        assert data["tables"][0]["html_path"]

        # Loading back from JSON should still render the table HTML from html_path
        loaded_doc = load_document(json_file)
        md = extract_markdown(loaded_doc)
        assert "<table>" in md
        assert 'rowspan="2"' in md


def test_parse_docx_output_markdown_and_cli(sample_docs_dir, monkeypatch, capsys):
    """Test parse_docx(output_markdown=...) and CLI --markdown / util markdown."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        md_file = tmp_path / "direct.md"
        cli_md = tmp_path / "cli.md"
        cli_json = tmp_path / "cli.json"
        util_md = tmp_path / "util.md"

        parse_docx(sample_docs_dir / "table_merged.docx", output_markdown=str(md_file))
        assert md_file.exists()
        assert "<table>" in md_file.read_text(encoding="utf-8")

        # Test docxtox-parse with both --json and --markdown
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "docxtox-parse",
                str(sample_docs_dir / "table_merged.docx"),
                "--json",
                str(cli_json),
                "--markdown",
                str(cli_md),
            ],
        )
        parse_main()
        captured = capsys.readouterr()
        assert "JSON output written" in captured.out
        assert "Markdown output written" in captured.out
        assert cli_json.exists()
        assert cli_md.exists()
        assert "<table>" in cli_md.read_text(encoding="utf-8")

        # Test docxtox-util markdown
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "docxtox-util",
                str(sample_docs_dir / "formatted_text.docx"),
                "markdown",
                "--output",
                str(util_md),
            ],
        )
        util_main()
        assert util_md.exists()
        util_content = util_md.read_text(encoding="utf-8")
        assert "**Text that is bold**" in util_content
        assert "<ins>Text that is underlined</ins>" in util_content


def test_toc_links_rewritten_to_markdown_heading_slugs(sample_docs_dir):
    """Test that TOC _Toc bookmark anchors are rewritten to active Markdown heading slugs."""
    doc = parse_docx(sample_docs_dir / "headings_hier_toc.docx")
    md = convert_to_markdown(doc)

    assert "#_Toc" not in md
    assert "- [1. Cars](#cars)" in md
    assert "  - [1.1. Hatchback:](#hatchback)" in md
    assert "  - [1.3. SUV (Sport Utility Vehicle):](#suv-sport-utility-vehicle)" in md

    toc_doc = parse_docx(sample_docs_dir / "toc_formats.docx")
    toc_md = convert_to_markdown(toc_doc)
    assert "#_Toc" not in toc_md
    assert "- [Title page Format](#title-page-format)" in toc_md
    assert (
        "- [Declaration and Approval or certification](#declaration-and-approval-or-certification)"
        in toc_md
    )


def test_internal_bookmark_links_and_duplicate_heading_slugs():
    """Test non-TOC internal bookmark links and deduplicated heading anchors."""
    doc = Document(
        paragraphs=[
            Paragraph(
                text="See First and Second.",
                runs=[TextRun(text="See First and Second.")],
                hyperlinks=[
                    Hyperlink(text="First", anchor="_Toc1"),
                    Hyperlink(text="Second", anchor="_Toc2"),
                ],
            ),
            Paragraph(
                text="Overview",
                style="Heading1",
                bookmarks=[Bookmark(id="1", name="_Toc1")],
            ),
            Paragraph(
                text="Overview",
                style="Heading1",
                bookmarks=[Bookmark(id="2", name="_Toc2")],
            ),
        ]
    )
    md = convert_to_markdown(doc)
    assert "[First](#overview)" in md
    assert "[Second](#overview-1)" in md


def test_auto_extract_images_for_markdown_and_json(sample_docs_dir, monkeypatch):
    """Test lazy auto-extraction of images when --images-dir is omitted, and custom dir when provided."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)

        # 1. Markdown without images_output_dir -> auto-extracts to <stem>_images/ with relative links
        md_out = tmp_path / "doc_md.md"
        parse_docx(sample_docs_dir / "Image_with_paragraph.docx", output_markdown=str(md_out))
        auto_md_images = tmp_path / "doc_md_images"
        assert auto_md_images.is_dir()
        assert (auto_md_images / "image1.png").exists()
        md_content = md_out.read_text(encoding="utf-8")
        assert "![](doc_md_images/image1.png)" in md_content

        # 2. JSON without images_output_dir -> auto-extracts to <stem>_images/ and persists extracted_path
        json_out = tmp_path / "doc_json.json"
        parse_docx(sample_docs_dir / "Image_with_paragraph.docx", output_json=str(json_out))
        auto_json_images = tmp_path / "doc_json_images"
        assert auto_json_images.is_dir()
        assert (auto_json_images / "image1.png").exists()
        data = json.loads(json_out.read_text(encoding="utf-8"))
        first_img_path = data["paragraphs"][0]["images"][0]["extracted_path"]
        assert Path(first_img_path).exists()
        assert str(auto_json_images) in first_img_path

        # 3. Custom images_output_dir -> uses custom directory and generates relative links
        custom_imgs = tmp_path / "custom_assets"
        custom_md = tmp_path / "nested" / "custom.md"
        parse_docx(
            sample_docs_dir / "Image_with_paragraph.docx",
            output_markdown=str(custom_md),
            images_output_dir=str(custom_imgs),
        )
        assert (custom_imgs / "image1.png").exists()
        assert not (tmp_path / "nested" / "custom_images").exists()
        assert "![](../custom_assets/image1.png)" in custom_md.read_text(encoding="utf-8")

        # 4. Text-only doc -> does NOT create an empty _images directory
        text_md = tmp_path / "plain.md"
        parse_docx(sample_docs_dir / "simple_text.docx", output_markdown=str(text_md))
        assert not (tmp_path / "plain_images").exists()

        # 5. docxtox-util markdown --output -> auto-extracts images next to output file
        util_md = tmp_path / "util_img.md"
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "docxtox-util",
                str(sample_docs_dir / "Image_with_paragraph.docx"),
                "markdown",
                "--output",
                str(util_md),
            ],
        )
        util_main()
        assert (tmp_path / "util_img_images" / "image1.png").exists()
        assert "![](util_img_images/image1.png)" in util_md.read_text(encoding="utf-8")



