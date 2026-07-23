# 📋 FancyCopy

**FancyCopy** is a modern, lightweight, cross-platform floating GUI toolbar for **Windows** and **Linux**. It monitors the system clipboard in real time, automatically detects code snippets vs plain text, formats code syntax blocks with programming language tags, deduplicates redundant copies, and logs everything with timestamps into a Markdown document.

---

## ✨ Key Features

- **🎨 Compact Floating GUI Bar**: Modern dark-mode toolbar that stays on top of other windows.
- **⏯️ Start / Stop Control**: Instantly pause or resume clipboard monitoring with a single click.
- **⚡ Smart Language Detection**: Powered by `Pygments` & regex heuristics to recognize Python, JavaScript, TypeScript, HTML, CSS, JSON, SQL, Shell, C++, Rust, Go, and more.
- **🛡️ Deduplication Engine ("Skip Redundant Copies")**: Filters out empty clips, consecutive identical copies (re-copies), and session duplicates.
- **🕒 Timestamps & Markdown Output**: Automatically appends entries with clean headers, date/time, and code block syntax fences (e.g. ```` ```python ````).
- **📁 Custom Target Selector**: Easily pick or switch destination Markdown files (`.md`).
- **📌 Always On Top & Pinning**: Keep the bar visible across all OS windows or unpin it.
- **🐧 Linux & 🪟 Windows Support**: Fully compatible with both operating systems.

---

## 🚀 Quick Start (Development)

### Prerequisites
- Python 3.10+

### Setup & Run
```bash
# Clone repository
git clone https://github.com/user/fancycopy.git
cd fancycopy

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Launch application
python main.py
```

---

## 🧪 Running Unit Tests

Run automated tests for deduplication, code detection, and markdown formatting:
```bash
PYTHONPATH=. .venv/bin/pytest tests/
```

---

## 📦 Building Standalone Executable (Windows & Linux)

To package FancyCopy into a single standalone executable:

```bash
python build.py
```

The compiled executable will be placed in the `dist/` directory (`dist/FancyCopy` on Linux or `dist/FancyCopy.exe` on Windows).
