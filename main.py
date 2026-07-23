import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from src.config import Config
from src.clipboard_service import ClipboardService
from src.ui.gui_bar import FancyCopyGUIBar

def main():
    # High DPI scaling support
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName("FancyCopy")
    app.setOrganizationName("FancyCopy")

    config = Config.load()
    clipboard_service = ClipboardService(config)
    gui_bar = FancyCopyGUIBar(clipboard_service, config)

    # Position at top-center of primary screen
    screen = QApplication.primaryScreen()
    if screen:
        screen_geometry = screen.availableGeometry()
        bar_width = 540
        bar_height = 48
        x = screen_geometry.x() + (screen_geometry.width() - bar_width) // 2
        y = screen_geometry.y() + 40
        gui_bar.setGeometry(x, y, bar_width, bar_height)

    gui_bar.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
