import sys
import tempfile
from pathlib import Path
import pytest

from docxtox.cli.parse import main as parse_main
from docxtox.cli.util import main as util_main


def test_cli_parse_help(monkeypatch, capsys):
    """Test CLI docxtox-parse --help."""
    monkeypatch.setattr(sys, "argv", ["docxtox-parse", "--help"])
    with pytest.raises(SystemExit) as exc_info:
        parse_main()
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert "Extract and parse DOCX" in captured.out


def test_cli_parse_execution(simple_text_docx, monkeypatch, capsys):
    """Test running docxtox-parse on a sample file."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        json_out = tmp.name

    try:
        monkeypatch.setattr(
            sys, "argv", ["docxtox-parse", str(simple_text_docx), "--json", json_out]
        )
        parse_main()
        captured = capsys.readouterr()
        assert "Extraction completed" in captured.out or "JSON output written" in captured.out
        assert Path(json_out).exists()
    finally:
        Path(json_out).unlink(missing_ok=True)


def test_cli_util_text(simple_text_docx, monkeypatch, capsys):
    """Test running docxtox-util text subcommand."""
    monkeypatch.setattr(sys, "argv", ["docxtox-util", str(simple_text_docx), "text"])
    util_main()
    captured = capsys.readouterr()
    assert "simple line of text" in captured.out
