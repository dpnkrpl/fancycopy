import sys
import os
from pathlib import Path
from PySide6.QtCore import Qt, QPoint, QSize
from PySide6.QtGui import QMouseEvent, QAction, QColor, QActionGroup
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QPushButton, QLabel, QFileDialog,
    QGraphicsDropShadowEffect, QMenu, QToolButton, QMessageBox
)

from src.clipboard_service import ClipboardService
from src.config import Config

THEME_PRESETS = {
    "mica": {
        "name": "Windows 11 Mica",
        "icon": "🟦",
        "stylesheet": """
QWidget#MainWidget {
    background-color: rgba(30, 30, 38, 0.95);
    border: 1px solid rgba(255, 255, 255, 0.12);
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
    background-color: rgba(45, 45, 55, 0.8);
    color: #f4f4f5;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 6px;
    font-size: 13px;
    font-family: 'Segoe UI Emoji', 'Segoe UI', sans-serif;
}

QPushButton:hover, QToolButton:hover {
    background-color: rgba(65, 65, 80, 0.9);
    color: #ffffff;
    border-color: #38bdf8;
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
    background-color: #18181b;
    border: 1px solid rgba(255, 255, 255, 0.15);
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
    },
    "cyberpunk": {
        "name": "Cyberpunk Neon",
        "icon": "🔮",
        "stylesheet": """
QWidget#MainWidget {
    background-color: #0d0814;
    border: 1px solid #ff007f;
    border-radius: 8px;
}

QLabel#BrandLabel {
    color: #facc15;
    font-family: 'Segoe UI', 'Inter', 'Ubuntu', sans-serif;
    font-weight: bold;
    font-size: 13px;
    padding-left: 4px;
    padding-right: 4px;
}

QPushButton, QToolButton {
    background-color: #1a0e29;
    color: #00f3ff;
    border: 1px solid #00f3ff;
    border-radius: 6px;
    font-size: 13px;
    font-family: 'Segoe UI Emoji', 'Segoe UI', sans-serif;
}

QPushButton:hover, QToolButton:hover {
    background-color: #ff007f;
    color: #ffffff;
    border-color: #ff007f;
}

QPushButton#ToggleBtn[listening="true"] {
    background-color: #059669;
    color: #00f3ff;
    border-color: #10b981;
}

QPushButton#ToggleBtn[listening="true"]:hover {
    background-color: #047857;
    color: #ffffff;
}

QPushButton#ToggleBtn[listening="false"] {
    background-color: #b91c1c;
    color: #facc15;
    border-color: #f87171;
}

QPushButton#ToggleBtn[listening="false"]:hover {
    background-color: #991b1b;
}

QToolButton#CloseBtn:hover {
    background-color: #ff007f;
    color: #ffffff;
    border-color: #ff007f;
}

QToolButton::menu-indicator {
    image: none;
    width: 0px;
}

QMenu {
    background-color: #0d0814;
    border: 1px solid #ff007f;
    color: #00f3ff;
    font-size: 12px;
}

QMenu::item {
    padding: 6px 16px;
}

QMenu::item:selected {
    background-color: #ff007f;
    color: #ffffff;
}
"""
    },
    "dark_oled": {
        "name": "Dark OLED",
        "icon": "🖤",
        "stylesheet": """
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
    },
    "nord": {
        "name": "Nord Arctic",
        "icon": "🧊",
        "stylesheet": """
QWidget#MainWidget {
    background-color: #2e3440;
    border: 1px solid #4c566a;
    border-radius: 8px;
}

QLabel#BrandLabel {
    color: #88c0d0;
    font-family: 'Segoe UI', 'Inter', 'Ubuntu', sans-serif;
    font-weight: bold;
    font-size: 13px;
    padding-left: 4px;
    padding-right: 4px;
}

QPushButton, QToolButton {
    background-color: #3b4252;
    color: #eceff4;
    border: 1px solid #4c566a;
    border-radius: 6px;
    font-size: 13px;
    font-family: 'Segoe UI Emoji', 'Segoe UI', sans-serif;
}

QPushButton:hover, QToolButton:hover {
    background-color: #434c5e;
    color: #ffffff;
    border-color: #88c0d0;
}

QPushButton#ToggleBtn[listening="true"] {
    background-color: #a3be8c;
    color: #2e3440;
    border-color: #a3be8c;
}

QPushButton#ToggleBtn[listening="true"]:hover {
    background-color: #8fbcbb;
    color: #2e3440;
}

QPushButton#ToggleBtn[listening="false"] {
    background-color: #bf616a;
    color: #eceff4;
    border-color: #bf616a;
}

QPushButton#ToggleBtn[listening="false"]:hover {
    background-color: #d08770;
}

QToolButton#CloseBtn:hover {
    background-color: #bf616a;
    color: #eceff4;
    border-color: #bf616a;
}

QToolButton::menu-indicator {
    image: none;
    width: 0px;
}

QMenu {
    background-color: #2e3440;
    border: 1px solid #4c566a;
    color: #eceff4;
    font-size: 12px;
}

QMenu::item {
    padding: 6px 16px;
}

QMenu::item:selected {
    background-color: #434c5e;
    color: #88c0d0;
}
"""
    },
    "solarized": {
        "name": "Solarized Dark",
        "icon": "☀️",
        "stylesheet": """
QWidget#MainWidget {
    background-color: #002b36;
    border: 1px solid #073642;
    border-radius: 8px;
}

QLabel#BrandLabel {
    color: #b58900;
    font-family: 'Segoe UI', 'Inter', 'Ubuntu', sans-serif;
    font-weight: bold;
    font-size: 13px;
    padding-left: 4px;
    padding-right: 4px;
}

QPushButton, QToolButton {
    background-color: #073642;
    color: #839496;
    border: 1px solid #586e75;
    border-radius: 6px;
    font-size: 13px;
    font-family: 'Segoe UI Emoji', 'Segoe UI', sans-serif;
}

QPushButton:hover, QToolButton:hover {
    background-color: #586e75;
    color: #fdf6e3;
    border-color: #2aa198;
}

QPushButton#ToggleBtn[listening="true"] {
    background-color: #859900;
    color: #002b36;
    border-color: #859900;
}

QPushButton#ToggleBtn[listening="true"]:hover {
    background-color: #2aa198;
    color: #002b36;
}

QPushButton#ToggleBtn[listening="false"] {
    background-color: #dc322f;
    color: #fdf6e3;
    border-color: #dc322f;
}

QPushButton#ToggleBtn[listening="false"]:hover {
    background-color: #cb4b16;
}

QToolButton#CloseBtn:hover {
    background-color: #dc322f;
    color: #fdf6e3;
    border-color: #dc322f;
}

QToolButton::menu-indicator {
    image: none;
    width: 0px;
}

QMenu {
    background-color: #002b36;
    border: 1px solid #073642;
    color: #839496;
    font-size: 12px;
}

QMenu::item {
    padding: 6px 16px;
}

QMenu::item:selected {
    background-color: #073642;
    color: #2aa198;
}
"""
    }
}

class fancycopyGUIBar(QWidget):
    def __init__(self, clipboard_service: ClipboardService, config: Config):
        super().__init__()
        self.service = clipboard_service
        self.config = config
        self._drag_pos = QPoint()

        self.init_ui()

    def init_ui(self) -> None:
        self.setObjectName("MainWidget")
        self.apply_theme(self.config.theme)
        self.setWindowOpacity(self.config.opacity)
        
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

        plain_text_action = QAction("📄 Plain Text Mode (No Code/Timestamps)", self, checkable=True)
        plain_text_action.setChecked(self.config.plain_text_mode)
        plain_text_action.triggered.connect(self._toggle_plain_text_mode)
        menu.addAction(plain_text_action)

        clear_hist_action = QAction("Clear Session Memory", self)
        clear_hist_action.triggered.connect(self._clear_session_memory)
        menu.addAction(clear_hist_action)

        menu.addSeparator()

        # 🎨 Theme Presets Submenu
        theme_menu = menu.addMenu("🎨 Theme Presets")
        theme_group = QActionGroup(self)
        theme_group.setExclusive(True)

        for theme_key, theme_data in THEME_PRESETS.items():
            action = QAction(f"{theme_data['icon']} {theme_data['name']}", self, checkable=True)
            if theme_key == self.config.theme:
                action.setChecked(True)
            action.triggered.connect(lambda _, key=theme_key: self.apply_theme(key))
            theme_group.addAction(action)
            theme_menu.addAction(action)

        # ✨ Window Opacity Submenu
        opacity_menu = menu.addMenu("✨ Window Opacity")
        opacity_group = QActionGroup(self)
        opacity_group.setExclusive(True)

        OPACITY_PRESETS = [
            ("100% (Solid)", 1.0),
            ("90% (Glass)", 0.90),
            ("80% (Translucent)", 0.80),
            ("70% (Stealth)", 0.70),
            ("60% (Ghost)", 0.60),
        ]

        for label, val in OPACITY_PRESETS:
            action = QAction(label, self, checkable=True)
            if abs(self.config.opacity - val) < 0.04:
                action.setChecked(True)
            action.triggered.connect(lambda _, opacity_val=val: self.apply_opacity(opacity_val))
            opacity_group.addAction(action)
            opacity_menu.addAction(action)

        menu.addSeparator()

        open_file_action = QAction("Open Markdown Log File", self)
        open_file_action.triggered.connect(self._open_markdown_file)
        menu.addAction(open_file_action)

        self.settings_btn.setMenu(menu)
        self.settings_btn.setPopupMode(QToolButton.InstantPopup)

    def apply_theme(self, theme_key: str) -> None:
        if theme_key not in THEME_PRESETS:
            theme_key = "mica"
        self.config.theme = theme_key
        self.config.save()
        self.setStyleSheet(THEME_PRESETS[theme_key]["stylesheet"])

    def apply_opacity(self, opacity_val: float) -> None:
        self.config.opacity = opacity_val
        self.config.save()
        self.setWindowOpacity(opacity_val)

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

    def _toggle_plain_text_mode(self, checked: bool) -> None:
        self.config.plain_text_mode = checked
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
