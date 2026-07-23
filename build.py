import sys
import shutil
import subprocess
from pathlib import Path

def build():
    if sys.platform == "win32":
        try:
            subprocess.run(["taskkill", "/f", "/im", "fancycopy.exe"], capture_output=True)
            subprocess.run(["taskkill", "/f", "/im", "FancyCopy.exe"], capture_output=True)
        except Exception:
            pass

    shutil.rmtree("build", ignore_errors=True)

    target_exe = Path("dist/fancycopy.exe")
    if target_exe.exists():
        try:
            target_exe.unlink(missing_ok=True)
        except Exception:
            pass

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=fancycopy",
        "--onefile",
        "--noconsole",
        "--clean",
        "--icon=assets/icon.ico",
        "--add-data=assets;assets",
        "--hidden-import=PySide6.QtCore",
        "--hidden-import=PySide6.QtGui",
        "--hidden-import=PySide6.QtWidgets",
        "--hidden-import=pygments.lexers",
        "--hidden-import=pygments.styles",
        "main.py"
    ]

    print(f"[fancycopy Build] Executing command: {' '.join(cmd)}")
    result = subprocess.run(cmd)

    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass

    if result.returncode == 0:
        dist_path = Path("dist")
        print("\n[SUCCESS] Build successful!")
        print(f"Executable output directory: {dist_path.resolve()}")
    else:
        print(f"\n[ERROR] Build failed with exit code: {result.returncode}")
        sys.exit(result.returncode)

if __name__ == "__main__":
    build()
