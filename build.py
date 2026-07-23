import sys
import subprocess
from pathlib import Path

def build():
    print("[FancyCopy Build] Starting PyInstaller build process...")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=FancyCopy",
        "--onefile",
        "--noconsole",
        "--clean",
        "--hidden-import=PySide6.QtCore",
        "--hidden-import=PySide6.QtGui",
        "--hidden-import=PySide6.QtWidgets",
        "--hidden-import=pygments.lexers",
        "--hidden-import=pygments.styles",
        "main.py"
    ]

    print(f"[FancyCopy Build] Executing command: {' '.join(cmd)}")
    result = subprocess.run(cmd)

    if result.returncode == 0:
        dist_path = Path("dist")
        print("\n✨ Build successful!")
        print(f"Executable output directory: {dist_path.resolve()}")
    else:
        print(f"\n❌ Build failed with exit code: {result.returncode}")
        sys.exit(result.returncode)

if __name__ == "__main__":
    build()
