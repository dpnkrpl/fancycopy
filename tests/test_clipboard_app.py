import os
import pytest
from pathlib import Path
from src.deduplicator import Deduplicator
from src.code_detector import CodeDetector
from src.markdown_writer import MarkdownWriter

def test_deduplicator():
    dedup = Deduplicator(max_history_size=5)

    # Empty / whitespace tests
    assert dedup.is_duplicate("") is True
    assert dedup.is_duplicate("   \n\t  ") is True

    # Unique clip
    text1 = "print('Hello FancyCopy')"
    assert dedup.is_duplicate(text1) is False
    dedup.record(text1)

    # Consecutive duplicate
    assert dedup.is_duplicate(text1) is True

    # New clip
    text2 = "const x = 42;"
    assert dedup.is_duplicate(text2) is False
    dedup.record(text2)

    # Session duplicate check
    assert dedup.is_duplicate(text1) is True

    # Clear memory
    dedup.clear()
    assert dedup.is_duplicate(text1) is False

def test_code_detector_python():
    py_code = """
def calculate_sum(a, b):
    return a + b
"""
    is_code, lang = CodeDetector.detect(py_code)
    assert is_code is True
    assert lang == "python"

def test_code_detector_javascript():
    js_code = """
const fetchData = async () => {
    const res = await fetch('/api/data');
    return res.json();
};
"""
    is_code, lang = CodeDetector.detect(js_code)
    assert is_code is True
    assert lang in ["javascript", "js", "typescript", "ts"]

def test_code_detector_json():
    json_data = '{"name": "FancyCopy", "version": "1.0", "active": true}'
    is_code, lang = CodeDetector.detect(json_data)
    assert is_code is True
    assert lang == "json"

def test_code_detector_plain_text():
    plain_text = "Just a regular note to remember buying groceries tomorrow."
    is_code, lang = CodeDetector.detect(plain_text)
    assert is_code is False

def test_markdown_writer(tmp_path):
    test_file = tmp_path / "test_clipboard.md"
    writer = MarkdownWriter(str(test_file))

    # Append plain text entry
    writer.append_entry("Simple plain note", is_code=False, lang_tag="")
    content = test_file.read_text(encoding="utf-8-sig")
    assert "# 📋 fancycopy Clipboard History" in content
    assert "Simple plain note" in content

    # Append Python code entry
    py_snippet = "x = [i * 2 for i in range(10)]"
    writer.append_entry(py_snippet, is_code=True, lang_tag="python")
    content_updated = test_file.read_text(encoding="utf-8")
    assert "```python" in content_updated
    assert py_snippet in content_updated

def test_markdown_writer_sanitizes_null_bytes(tmp_path):
    test_file = tmp_path / "test_sanitized.md"
    writer = MarkdownWriter(str(test_file))

    # Windows clipboard UTF-16 null byte padded string
    dirty_text = "H\x00e\x00l\x00l\x00o\x00 \x00W\x00o\x00r\x00l\x00d\x00"
    writer.append_entry(dirty_text, is_code=False, lang_tag="")

    content = test_file.read_text(encoding="utf-8")
    assert "\x00" not in content
    assert "Hello World" in content

def test_markdown_writer_image_entry(tmp_path):
    test_file = tmp_path / "test_image.md"
    writer = MarkdownWriter(str(test_file))

    relative_img = "assets/clip_20260723_205900.png"
    writer.append_image_entry(relative_img)

    content = test_file.read_text(encoding="utf-8")
    assert f"![Clipboard Image]({relative_img})" in content

def test_config_theme_and_opacity():
    from src.config import Config
    config = Config()
    assert config.theme == "mica"
    assert config.opacity == 0.92
    assert config.plain_text_mode is False

def test_theme_presets():
    from src.ui.gui_bar import THEME_PRESETS
    assert "mica" in THEME_PRESETS
    assert "cyberpunk" in THEME_PRESETS
    assert "dark_oled" in THEME_PRESETS
    assert "nord" in THEME_PRESETS
    assert "solarized" in THEME_PRESETS
    for key, data in THEME_PRESETS.items():
        assert "name" in data
        assert "icon" in data
        assert "stylesheet" in data
        assert "QWidget#MainWidget" in data["stylesheet"]

def test_markdown_writer_plain_text_mode(tmp_path):
    test_file = tmp_path / "test_plain.md"
    writer = MarkdownWriter(str(test_file))

    # Append Python code clip in plain_text_mode
    py_code = "def foo():\n    return 42"
    writer.append_entry(py_code, is_code=True, lang_tag="python", plain_text_mode=True)

    # Append another text clip
    writer.append_entry("Line two content", is_code=False, lang_tag="", plain_text_mode=True)

    content = test_file.read_text(encoding="utf-8")

    # Verify no timestamps (🕒) or code fences (```python) in appended entries
    assert "🕒" not in content
    assert "```python" not in content
    assert "def foo():\n    return 42\n\nLine two content" in content

