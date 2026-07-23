import sys
import os
from pathlib import Path
from PySide6.QtCore import Qt, QPoint, QSize
from PySide6.QtGui import QMouseEvent, QAction, QColor
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QPushButton, QLabel, QFileDialog,
    QGraphicsDropShadowEffect, QMenu, QToolButton, QMessageBox
)

from src.clipboard_service import ClipboardService
from src.config import Config

DARK_STYLESHEET = """
QWidget#MainWidget {
    background-color: #000000;
    border: 1px solid #27272a;
    border-radius: 8px;
}

QLabel#BrandLabel {
    color: #38bdf8;
    font-family: 'Segoe UI', 'Inter', 'Ubuntu', sans-serif;
    font-weight: bold;
    font-size: 13px;
    padding-left: 4px;
    padding-right: 4px;
}

QPushButton, QToolButton {
    background-color: #18181b;
    color: #f4f4f5;
    border: 1px solid #27272a;
    border-radius: 6px;
    font-size: 13px;
    font-family: 'Segoe UI Emoji', 'Segoe UI', sans-serif;
}

QPushButton:hover, QToolButton:hover {
    background-color: #27272a;
    color: #ffffff;
    border-color: #3f3f46;
}

QPushButton#ToggleBtn[listening="true"] {
    background-color: #15803d;
    color: #ffffff;
    border-color: #22c55e;
}

QPushButton#ToggleBtn[listening="true"]:hover {
    background-color: #166534;
}

QPushButton#ToggleBtn[listening="false"] {
    background-color: #991b1b;
    color: #ffffff;
    border-color: #ef4444;
}

QPushButton#ToggleBtn[listening="false"]:hover {
    background-color: #7f1d1d;
}

QToolButton#CloseBtn:hover {
    background-color: #991b1b;
    color: #ffffff;
    border-color: #ef4444;
}

QToolButton::menu-indicator {
    image: none;
    width: 0px;
}

QMenu {
    background-color: #09090b;
    border: 1px solid #27272a;
    color: #f4f4f5;
    font-size: 12px;
}

QMenu::item {
    padding: 6px 16px;
}

QMenu::item:selected {
    background-color: #27272a;
    color: #38bdf8;
}
"""

class fancycopyGUIBar(QWidget):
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

        # Set fixed compact dimensions to ensure zero UI overlap
        self.setFixedSize(290, 42)

        # Layout setup
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(6)

        # 1. Brand logo / title with copy count (Drag handle)
        self.brand_label = QLabel("fancycopy", self)
        self.brand_label.setObjectName("BrandLabel")
        self.brand_label.setToolTip("fancycopy clipboard monitor (Drag bar to move)")

        # 2. Single Start/Stop Toggle Button (Icon-only)
        self.toggle_btn = QPushButton("⏹", self)
        self.toggle_btn.setObjectName("ToggleBtn")
        self.toggle_btn.setFixedSize(30, 30)
        self.toggle_btn.setProperty("listening", "true")
        self.toggle_btn.setToolTip("Listening (Click to Stop monitoring)")
        self.toggle_btn.clicked.connect(self._toggle_listening)

        # 3. File icon button (Icon-only)
        self.file_btn = QPushButton("📁", self)
        self.file_btn.setObjectName("FileBtn")
        self.file_btn.setFixedSize(30, 30)
        self.file_btn.setToolTip(f"Target File: {self.config.output_file}\nClick to change destination file")
        self.file_btn.clicked.connect(self._choose_output_file)

        # 4. Settings icon button (Icon-only)
        self.settings_btn = QToolButton(self)
        self.settings_btn.setObjectName("SettingsBtn")
        self.settings_btn.setText("⚙")
        self.settings_btn.setFixedSize(30, 30)
        self.settings_btn.setToolTip("Settings & Options")
        self._build_settings_menu()

        # 5. Close icon button (Icon-only)
        self.close_btn = QToolButton(self)
        self.close_btn.setObjectName("CloseBtn")
        self.close_btn.setText("✕")
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.setToolTip("Close fancycopy")
        self.close_btn.clicked.connect(self.close)

        # Assemble layout in sequence
        layout.addWidget(self.brand_label)
        layout.addWidget(self.toggle_btn)
        layout.addWidget(self.file_btn)
        layout.addWidget(self.settings_btn)
        layout.addWidget(self.close_btn)

        # Add subtle drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 200))
        shadow.setOffset(0, 3)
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
            self.toggle_btn.setText("⏹")
            self.toggle_btn.setProperty("listening", "true")
            self.toggle_btn.setToolTip("Listening (Click to Stop monitoring)")
        else:
            self.toggle_btn.setText("▶")
            self.toggle_btn.setProperty("listening", "false")
            self.toggle_btn.setToolTip("Stopped (Click to Start monitoring)")

        self.toggle_btn.style().unpolish(self.toggle_btn)
        self.toggle_btn.style().polish(self.toggle_btn)

    def _on_clip_recorded(self, text: str, is_code: bool, lang_tag: str, count: int) -> None:
        self.brand_label.setText(f"fancycopy ({count})")
        preview = text.strip()[:30].replace("\n", " ")
        tag_str = f" [{lang_tag}]" if is_code and lang_tag else (" [code]" if is_code else "")
        self.brand_label.setToolTip(f"Clips recorded: {count}\nLast clip{tag_str}: {preview}...")

    def _choose_output_file(self) -> None:
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Select Markdown Log File", self.config.output_file, "Markdown Files (*.md);;All Files (*)"
        )
        if file_path:
            self.service.set_output_file(file_path)
            self.file_btn.setToolTip(f"Target File: {file_path}\nClick to change destination file")

    def _toggle_deduplicate(self, checked: bool) -> None:
        self.config.deduplicate = checked
        self.config.save()

    def _clear_session_memory(self) -> None:
        self.service.deduplicator.clear()
        QMessageBox.information(self, "fancycopy", "Deduplication session history cleared.")

    def _open_markdown_file(self) -> None:
        target = Path(self.config.output_file)
        if target.exists():
            if sys.platform == "win32":
                os.startfile(str(target))
            elif sys.platform == "darwin":
                import subprocess
                subprocess.run(["open", str(target)])
            else:
                import subprocess
                subprocess.run(["xdg-open", str(target)])
        else:
            QMessageBox.information(self, "fancycopy", f"Log file does not exist yet: {target}")

    # Frameless window drag implementation
    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if event.buttons() == Qt.LeftButton and not self._drag_pos.isNull():
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton:
            self._drag_pos = QPoint()
            self.config.window_x = self.x()
            self.config.window_y = self.y()
            self.config.save()
            event.accept()
