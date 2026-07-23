import sys
import os
from pathlib import Path
from PySide6.QtCore import Qt, QPoint, QSize
from PySide6.QtGui import QMouseEvent, QIcon, QFont, QAction, QColor
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QPushButton, QLabel, QFileDialog,
    QGraphicsDropShadowEffect, QMenu, QToolButton, QMessageBox
)

from src.clipboard_service import ClipboardService
from src.config import Config

DARK_STYLESHEET = """
QWidget#MainWidget {
    background-color: #1e1e2e;
    border: 1px solid #313244;
    border-radius: 10px;
}

QLabel {
    color: #cdd6f4;
    font-family: 'Segoe UI', 'Inter', 'Ubuntu', sans-serif;
    font-size: 13px;
    font-weight: 500;
}

QLabel#BrandLabel {
    color: #89b4fa;
    font-weight: bold;
    font-size: 14px;
    padding-left: 4px;
}

QLabel#StatusBadge {
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: bold;
}

QLabel#StatusBadge[listening="true"] {
    background-color: #1d3b2b;
    color: #a6e3a1;
    border: 1px solid #2e6243;
}

QLabel#StatusBadge[listening="false"] {
    background-color: #3b2128;
    color: #f38ba8;
    border: 1px solid #63303d;
}

QPushButton#StartStopBtn {
    border-radius: 6px;
    padding: 5px 12px;
    font-weight: bold;
    font-size: 12px;
}

QPushButton#StartStopBtn[listening="true"] {
    background-color: #f38ba8;
    color: #11111b;
}

QPushButton#StartStopBtn[listening="true"]:hover {
    background-color: #eba0b5;
}

QPushButton#StartStopBtn[listening="false"] {
    background-color: #a6e3a1;
    color: #11111b;
}

QPushButton#StartStopBtn[listening="false"]:hover {
    background-color: #b4befe;
}

QToolButton, QPushButton#ActionBtn {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 12px;
}

QToolButton:hover, QPushButton#ActionBtn:hover {
    background-color: #45475a;
    color: #ffffff;
}

QToolButton#PinBtn[pinned="true"] {
    background-color: #89b4fa;
    color: #11111b;
}

QMenu {
    background-color: #1e1e2e;
    border: 1px solid #45475a;
    color: #cdd6f4;
}

QMenu::item {
    padding: 6px 20px;
}

QMenu::item:selected {
    background-color: #313244;
    color: #89b4fa;
}
"""

class FancyCopyGUIBar(QWidget):
    def __init__(self, clipboard_service: ClipboardService, config: Config):
        super().__init__()
        self.service = clipboard_service
        self.config = config
        self._drag_pos = QPoint()

        self.init_ui()

    def init_ui(self) -> None:
        self.setObjectName("MainWidget")
        self.setStyleSheet(DARK_STYLESHEET)
        
        # Window Flags for frameless stay-on-top GUI bar
        flags = Qt.WindowFlags(Qt.FramelessWindowHint | Qt.Tool)
        if self.config.stay_on_top:
            flags |= Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Layout setup
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(10)

        # Drag handle / App Title
        self.brand_label = QLabel("📋 FancyCopy", self)
        self.brand_label.setObjectName("BrandLabel")
        self.brand_label.setToolTip("Drag bar from here")

        # Status badge (LISTENING / STOPPED)
        self.status_badge = QLabel("LISTENING", self)
        self.status_badge.setObjectName("StatusBadge")
        self.status_badge.setProperty("listening", "true")

        # Start / Stop Toggle Button
        self.toggle_btn = QPushButton("⏹ Stop", self)
        self.toggle_btn.setObjectName("StartStopBtn")
        self.toggle_btn.setProperty("listening", "true")
        self.toggle_btn.clicked.connect(self._toggle_listening)

        # Clips counter
        self.counter_label = QLabel("0 clips", self)
        self.counter_label.setToolTip("Number of clips logged in this session")

        # Target file button
        output_filename = Path(self.config.output_file).name
        self.file_btn = QPushButton(f"📁 {output_filename}", self)
        self.file_btn.setObjectName("ActionBtn")
        self.file_btn.setToolTip(f"Target: {self.config.output_file}\nClick to change destination file")
        self.file_btn.clicked.connect(self._choose_output_file)

        # Pin / Stay on top button
        self.pin_btn = QToolButton(self)
        self.pin_btn.setObjectName("PinBtn")
        self.pin_btn.setText("📌")
        self.pin_btn.setProperty("pinned", "true" if self.config.stay_on_top else "false")
        self.pin_btn.setToolTip("Toggle Always on Top")
        self.pin_btn.clicked.connect(self._toggle_stay_on_top)

        # Options Menu Button
        self.settings_btn = QToolButton(self)
        self.settings_btn.setText("⚙")
        self.settings_btn.setToolTip("Settings & Options")
        self._build_settings_menu()

        # Close button
        self.close_btn = QToolButton(self)
        self.close_btn.setText("✕")
        self.close_btn.setToolTip("Exit FancyCopy")
        self.close_btn.clicked.connect(self.close)

        # Assemble layout
        layout.addWidget(self.brand_label)
        layout.addWidget(self.status_badge)
        layout.addWidget(self.toggle_btn)
        layout.addWidget(self.counter_label)
        layout.addWidget(self.file_btn)
        layout.addWidget(self.pin_btn)
        layout.addWidget(self.settings_btn)
        layout.addWidget(self.close_btn)

        # Add drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

        # Connect clipboard service signals
        self.service.clip_recorded.connect(self._on_clip_recorded)
        self.service.status_changed.connect(self._on_status_changed)

        # Start service
        self.service.start_listening()

    def _build_settings_menu(self) -> None:
        menu = QMenu(self)

        dedup_action = QAction("Skip Redundant Copies", self, checkable=True)
        dedup_action.setChecked(self.config.deduplicate)
        dedup_action.triggered.connect(self._toggle_deduplicate)
        menu.addAction(dedup_action)

        clear_hist_action = QAction("Clear Session Memory", self)
        clear_hist_action.triggered.connect(self._clear_session_memory)
        menu.addAction(clear_hist_action)

        menu.addSeparator()

        open_file_action = QAction("Open Markdown Log File", self)
        open_file_action.triggered.connect(self._open_markdown_file)
        menu.addAction(open_file_action)

        self.settings_btn.setMenu(menu)
        self.settings_btn.setPopupMode(QToolButton.InstantPopup)

    def _toggle_listening(self) -> None:
        if self.service.is_listening:
            self.service.stop_listening()
        else:
            self.service.start_listening()

    def _on_status_changed(self, listening: bool) -> None:
        if listening:
            self.status_badge.setText("LISTENING")
            self.status_badge.setProperty("listening", "true")
            self.toggle_btn.setText("⏹ Stop")
            self.toggle_btn.setProperty("listening", "true")
        else:
            self.status_badge.setText("STOPPED")
            self.status_badge.setProperty("listening", "false")
            self.toggle_btn.setText("▶ Start")
            self.toggle_btn.setProperty("listening", "false")

        # Re-apply styles for property update
        self.status_badge.style().unpolish(self.status_badge)
        self.status_badge.style().polish(self.status_badge)
        self.toggle_btn.style().unpolish(self.toggle_btn)
        self.toggle_btn.style().polish(self.toggle_btn)

    def _on_clip_recorded(self, text: str, is_code: bool, lang_tag: str, count: int) -> None:
        self.counter_label.setText(f"{count} clips")
        preview = text.strip()[:30].replace("\n", " ")
        tag_str = f" [{lang_tag}]" if is_code and lang_tag else (" [code]" if is_code else "")
        self.counter_label.setToolTip(f"Last clip{tag_str}: {preview}...")

    def _choose_output_file(self) -> None:
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Select Markdown Log File", self.config.output_file, "Markdown Files (*.md);;All Files (*)"
        )
        if file_path:
            self.service.set_output_file(file_path)
            output_filename = Path(file_path).name
            self.file_btn.setText(f"📁 {output_filename}")
            self.file_btn.setToolTip(f"Target: {file_path}\nClick to change destination file")

    def _toggle_stay_on_top(self) -> None:
        self.config.stay_on_top = not self.config.stay_on_top
        self.config.save()

        self.pin_btn.setProperty("pinned", "true" if self.config.stay_on_top else "false")
        self.pin_btn.style().unpolish(self.pin_btn)
        self.pin_btn.style().polish(self.pin_btn)

        flags = self.windowFlags()
        if self.config.stay_on_top:
            flags |= Qt.WindowStaysOnTopHint
        else:
            flags &= ~Qt.WindowStaysOnTopHint

        self.setWindowFlags(flags)
        self.show()

    def _toggle_deduplicate(self, checked: bool) -> None:
        self.config.deduplicate = checked
        self.config.save()

    def _clear_session_memory(self) -> None:
        self.service.deduplicator.clear()
        QMessageBox.information(self, "FancyCopy", "Deduplication session history cleared.")

    def _open_markdown_file(self) -> None:
        target = Path(self.config.output_file)
        if target.exists():
            import subprocess
            if sys.platform == "win32":
                os.startfile(str(target))
            elif sys.platform == "darwin":
                subprocess.run(["open", str(target)])
            else:
                subprocess.run(["xdg-open", str(target)])
        else:
            QMessageBox.information(self, "FancyCopy", f"Log file does not exist yet: {target}")

    # Frameless window drag implementation
    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if event.buttons() == Qt.LeftButton and not self._drag_pos.isNull():
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
