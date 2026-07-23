from PySide6.QtCore import QObject, Signal, QTimer
from PySide6.QtWidgets import QApplication
from typing import Optional

from src.deduplicator import Deduplicator
from src.code_detector import CodeDetector
from src.markdown_writer import MarkdownWriter
from src.config import Config

class ClipboardService(QObject):
    """Monitors system clipboard for new text/code clips, deduplicates, and logs to markdown."""

    # Signal emitted when a new clip is recorded: (text, is_code, lang_tag, clip_count)
    clip_recorded = Signal(str, bool, str, int)
    status_changed = Signal(bool)  # True = Listening, False = Stopped

    def __init__(self, config: Config):
        super().__init__()
        self.config = config
        self.is_listening: bool = False
        self.recorded_count: int = 0

        self.deduplicator = Deduplicator()
        self.markdown_writer = MarkdownWriter(config.output_file)

        # Polling timer safety fallback for X11/Wayland and Windows clipboards
        self.poll_timer = QTimer(self)
        self.poll_timer.setInterval(config.polling_interval_ms)
        self.poll_timer.timeout.connect(self._check_clipboard)

        self._last_raw_clipboard_text: Optional[str] = None

    def start_listening(self) -> None:
        """Start listening for clipboard changes."""
        if self.is_listening:
            return

        self.is_listening = True
        clipboard = QApplication.clipboard()
        
        # Connect native signal
        try:
            clipboard.dataChanged.connect(self._on_clipboard_data_changed)
        except Exception:
            pass

        # Start timer poll fallback
        self.poll_timer.start()
        self.status_changed.emit(True)

    def stop_listening(self) -> None:
        """Stop listening for clipboard changes."""
        if not self.is_listening:
            return

        self.is_listening = False
        self.poll_timer.stop()

        clipboard = QApplication.clipboard()
        try:
            clipboard.dataChanged.disconnect(self._on_clipboard_data_changed)
        except Exception:
            pass

        self.status_changed.emit(False)

    def set_output_file(self, filepath: str) -> None:
        """Update target markdown file path."""
        self.config.output_file = filepath
        self.config.save()
        self.markdown_writer.set_target_filepath(filepath)

    def _on_clipboard_data_changed(self) -> None:
        """Handler for PySide6 clipboard dataChanged signal."""
        if self.is_listening:
            self._check_clipboard()

    def _check_clipboard(self) -> None:
        """Check clipboard contents, process deduplication and format entry."""
        if not self.is_listening:
            return

        clipboard = QApplication.clipboard()
        text = clipboard.text()

        if not text or not text.strip():
            return

        # Skip if exact same raw string check
        if text == self._last_raw_clipboard_text:
            return

        self._last_raw_clipboard_text = text

        # Check deduplication engine
        if self.config.deduplicate and self.deduplicator.is_duplicate(text):
            return

        # Record in deduplication cache
        self.deduplicator.record(text)

        # Detect code & language
        is_code, lang_tag = CodeDetector.detect(text)

        # Append entry to Markdown file
        success = self.markdown_writer.append_entry(text, is_code, lang_tag)
        if success:
            self.recorded_count += 1
            self.clip_recorded.emit(text, is_code, lang_tag, self.recorded_count)
