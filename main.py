import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from src.config import Config
from src.clipboard_service import ClipboardService
from src.ui.gui_bar import fancycopyGUIBar

def get_icon_path() -> str:
    if hasattr(sys, "_MEIPASS"):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).parent
    
    png_icon = base_path / "assets" / "fancycopy.png"
    if png_icon.exists():
        return str(png_icon)
    return str(base_path / "assets" / "icon.ico")

def main():
    # High DPI scaling support
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName("fancycopy")
    app.setOrganizationName("fancycopy")

    icon_path = get_icon_path()
    if Path(icon_path).exists():
        app.setWindowIcon(QIcon(icon_path))

    config = Config.load()
    clipboard_service = ClipboardService(config)
    gui_bar = fancycopyGUIBar(clipboard_service, config)

    if Path(icon_path).exists():
        gui_bar.setWindowIcon(QIcon(icon_path))

    bar_height = gui_bar.height()

    screen = QApplication.primaryScreen()
    if screen:
        screen_geometry = screen.availableGeometry()

        # Restore saved window position if valid, otherwise default to flush bottom-left corner above taskbar
        if (config.window_x is not None and config.window_y is not None and
            screen_geometry.contains(config.window_x, config.window_y)):
            gui_bar.move(config.window_x, config.window_y)
        else:
            x = screen_geometry.x()
            y = screen_geometry.y() + screen_geometry.height() - bar_height
            gui_bar.move(x, y)

    gui_bar.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
