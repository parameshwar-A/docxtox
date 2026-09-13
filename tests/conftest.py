import os
from pathlib import Path
import pytest

@pytest.fixture
def sample_docs_dir() -> Path:
    """Path to the sample_docs directory."""
    return Path(__file__).parent.parent / "sample_docs"

@pytest.fixture
def simple_text_docx(sample_docs_dir) -> Path:
    return sample_docs_dir / "simple_text.docx"

@pytest.fixture
def headings_docx(sample_docs_dir) -> Path:
    return sample_docs_dir / "headings_hier.docx"

@pytest.fixture
def table_docx(sample_docs_dir) -> Path:
    return sample_docs_dir / "simple_table.docx"

@pytest.fixture
def header_footer_docx(sample_docs_dir) -> Path:
    return sample_docs_dir / "header_footer.docx"

@pytest.fixture
def toc_docx(sample_docs_dir) -> Path:
    return sample_docs_dir / "toc_formats.docx"
