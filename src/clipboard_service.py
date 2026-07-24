from datetime import datetime
from PySide6.QtCore import QObject, Signal, QTimer
from PySide6.QtWidgets import QApplication
from pathlib import Path
from typing import Optional

from src.deduplicator import Deduplicator
from src.code_detector import CodeDetector
from src.markdown_writer import MarkdownWriter
from src.config import Config

class ClipboardService(QObject):
    """Monitors system clipboard for new text/code/image clips, deduplicates, and logs to markdown."""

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
        self._last_image_cache_key: Optional[str] = None

        # Prime initial clipboard content so pre-existing clips are ignored on startup
        self._prime_clipboard_state()

    def _prime_clipboard_state(self) -> None:
        """Prime last seen clipboard text/image so pre-existing clipboard contents are not auto-logged on startup."""
        try:
            clipboard = QApplication.clipboard()
            mime_data = clipboard.mimeData()
            if mime_data.hasImage():
                image = clipboard.image()
                if not image.isNull() and image.width() > 0 and image.height() > 0:
                    self._last_image_cache_key = f"{image.cacheKey()}_{image.width()}x{image.height()}"

            raw_text = clipboard.text()
            if raw_text:
                sanitized = raw_text.replace('\x00', '').replace('\ufeff', '').replace('\r\n', '\n')
                if sanitized.strip():
                    self._last_raw_clipboard_text = sanitized
                    self.deduplicator.record(sanitized)
        except Exception as e:
            print(f"[fancycopy ClipboardService] Error priming initial clipboard state: {e}")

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
        mime_data = clipboard.mimeData()

        # Check for image content first
        if mime_data.hasImage():
            image = clipboard.image()
            if not image.isNull() and image.width() > 0 and image.height() > 0:
                cache_key = f"{image.cacheKey()}_{image.width()}x{image.height()}"
                if cache_key != self._last_image_cache_key:
                    self._last_image_cache_key = cache_key
                    self._last_raw_clipboard_text = None

                    target_md = Path(self.config.output_file)
                    assets_dir = target_md.parent / "assets"
                    assets_dir.mkdir(parents=True, exist_ok=True)

                    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:18]
                    image_filename = f"clip_{timestamp_str}.png"
                    image_path = assets_dir / image_filename

                    if image.save(str(image_path), "PNG"):
                        relative_path = f"assets/{image_filename}"
                        success = self.markdown_writer.append_image_entry(relative_path)
                        if success:
                            self.recorded_count += 1
                            self.clip_recorded.emit(f"[Image {image.width()}x{image.height()}]", False, "image", self.recorded_count)
                            return

        text = clipboard.text()

        if not text:
            return

        # Sanitize Windows null bytes, BOMs, and carriage returns
        text = text.replace('\x00', '').replace('\ufeff', '').replace('\r\n', '\n')

        if not text.strip():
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
        success = self.markdown_writer.append_entry(
            text, is_code, lang_tag, plain_text_mode=self.config.plain_text_mode
        )
        if success:
            self.recorded_count += 1
            self.clip_recorded.emit(text, is_code, lang_tag, self.recorded_count)
