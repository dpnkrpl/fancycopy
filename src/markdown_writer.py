import os
from datetime import datetime
from pathlib import Path
from typing import Optional

class MarkdownWriter:
    """Formats and appends clipboard entries to target Markdown file."""

    def __init__(self, target_filepath: str = "clipboard_history.md"):
        self.target_filepath = Path(target_filepath)

    def set_target_filepath(self, filepath: str) -> None:
        """Update the target markdown file path."""
        self.target_filepath = Path(filepath)

    def _ensure_file_header(self) -> None:
        """Initialize new file with a header if it does not exist or is empty."""
        if not self.target_filepath.exists() or self.target_filepath.stat().st_size == 0:
            self.target_filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(self.target_filepath, "w", encoding="utf-8") as f:
                f.write("# 📋 FancyCopy Clipboard History\n\n")
                f.write("> Automatically captured and formatted clipboard snippets.\n\n---\n\n")

    def format_entry(self, text: str, is_code: bool, lang_tag: str, timestamp: Optional[str] = None) -> str:
        """Format clipboard snippet into a Markdown section."""
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        lines = [f"### 🕒 {timestamp}\n"]

        trimmed_text = text.rstrip()

        if is_code:
            code_fence_tag = lang_tag.strip().lower() if lang_tag else ""
            lines.append(f"```{code_fence_tag}")
            lines.append(trimmed_text)
            lines.append("```\n")
        else:
            # Plain text entry
            lines.append(trimmed_text)
            lines.append("\n")

        lines.append("---\n\n")
        return "\n".join(lines)

    def append_entry(self, text: str, is_code: bool, lang_tag: str) -> bool:
        """Append formatted entry to markdown file."""
        if not text or not text.strip():
            return False

        try:
            self._ensure_file_header()
            formatted_entry = self.format_entry(text, is_code, lang_tag)
            
            with open(self.target_filepath, "a", encoding="utf-8") as f:
                f.write(formatted_entry)
            
            return True
        except Exception as e:
            print(f"[FancyCopy MarkdownWriter] Error appending entry: {e}")
            return False
