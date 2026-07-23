<div align="center">

  <img src="assets/logo.png" alt="fancycopy logo" width="100"/>

  <h1>fancycopy</h1>

  <p>A modern, lightweight, cross-platform floating GUI toolbar for real-time clipboard monitoring, automatic code syntax tagging, image previews, and Markdown logging.</p>

  <p>
    <a href="https://github.com/user/fancycopy"><img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+"/></a>
    <a href="https://github.com/user/fancycopy"><img src="https://img.shields.io/badge/PySide6-Qt_6-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PySide6"/></a>
    <a href="https://github.com/user/fancycopy"><img src="https://img.shields.io/badge/Platform-Windows_%7C_Linux-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Platform"/></a>
    <a href="https://github.com/user/fancycopy"><img src="https://img.shields.io/badge/License-MIT-F7931E?style=for-the-badge&logo=open-source-initiative&logoColor=white" alt="License MIT"/></a>
  </p>

  <br />

  <img src="assets/fancycopy.png" alt="fancycopy banner" width="720" style="border-radius: 10px;"/>

</div>

<br />

---

## ✨ Key Features

- **🎨 Compact Floating GUI Bar**: Sleek, frameless black toolbar (`#000000`) designed to sit flush right above your OS taskbar.
- **⏯️ One-Touch Start / Stop**: Instantly pause or resume clipboard monitoring with a single compact button toggle (`⏹` / `▶`).
- **🖼️ Image Clipboard & Preview**: Automatically captures copied images (screenshots, browser images) into an `assets/` folder and logs inline Markdown previews (`![Clipboard Image](assets/clip_...png)`).
- **⚡ Smart Language Detection**: Powered by `Pygments` & regex heuristics to recognize Python, JavaScript, TypeScript, HTML, CSS, JSON, SQL, Shell, C++, Rust, Go, and more.
- **🛡️ Deduplication Engine**: Filters empty clips, consecutive re-copies, and session duplicates.
- **🕒 Timestamps & UTF-8 Encoding**: Appends formatted entries with timestamps into a UTF-8 Markdown file (`utf-8-sig`), preventing any Windows text encoding artifacts.
- **📍 Drag & Position Memory**: Drag the toolbar anywhere on your desktop and `fancycopy` automatically remembers its exact coordinates across app launches.
- **📁 Target File Selector**: Switch destination Markdown log files directly from the toolbar settings menu (`⚙`).

---

## 🚀 Quick Start (Development)

### Recommended: Windows Dev Launcher
Run the built-in development helper `dev` (CMD or PowerShell) to manage virtual environments, install dependencies, run tests, and package executables:

```cmd
:: Run application
dev

:: Run automated pytest suite
dev test

:: Package standalone executable (dist/fancycopy.exe)
dev build

:: Sync dependencies
dev install
```

> **PowerShell Direct Execution**: If calling `.\dev.ps1` directly under restricted PowerShell execution policies:
> ```powershell
> powershell -ExecutionPolicy Bypass -File .\dev.ps1 build
> ```

### Manual Setup
```bash
# 1. Clone repository
git clone https://github.com/user/fancycopy.git
cd fancycopy

# 2. Create & activate virtual environment
python -m venv .venv
.venv\Scripts\activate

# 3. Install requirements
pip install -r requirements.txt

# 4. Launch application
python main.py
```

---

## 🧪 Running Unit Tests

Run the automated unit test suite covering deduplication, code detection, markdown formatting, and image handling:

```cmd
dev test
```

---

## 📦 Building Standalone Executable

Package `fancycopy` into a single, zero-dependency standalone executable (`dist/fancycopy.exe` with application icon embedded):

```cmd
dev build
```

---

<div align="center">

  <br />

  <p>
    <b>fancycopy</b> is released under the <a href="LICENSE">MIT License</a>.
    <br />
    Made with ❤️ for developers and productivity enthusiasts.
  </p>

</div>
