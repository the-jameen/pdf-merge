# PDF Merge

A lightweight, no-nonsense tool to merge **multiple** PDF files. Built with Python + `pypdf` (stdlib-only GUI via tkinter).

## Features

- **Zero data processing** — Pure page concatenation, preserves all content/formatting/metadata
- **Unlimited files** — Merge 2, 5, 20+ PDFs in one go
- **Two interfaces:**
  - CLI: `pdf_merge.py` — scriptable, great for automation
  - GUI: `pdf_merge_gui.py` — drag & drop, reorder with ↑/↓, visual feedback
- **Single dependency** — `pypdf` only (GUI uses tkinter from stdlib)
- **Cross-platform** — Linux, macOS, Windows
- **Standalone Windows .exe** — No Python install needed on target machine
- **Auto-clear** — Ready for next batch immediately after merge

## Quick Start

### Download Pre-built Executable (Windows)

1. Go to [Releases](https://github.com/the-jameen/pdf-merge/releases)
2. Download `PDF_Merge.exe` from the latest release
3. Verify SHA256 checksum (provided in release notes)
4. Run — no installation needed

### Run from Source (All Platforms)

**Prerequisites:** Python 3.8+

```bash
# Clone
git clone https://github.com/the-jameen/pdf-merge.git
cd pdf-merge

# Create virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate     # Windows

# Install dependencies
pip install pypdf tkinterdnd2  # tkinterdnd2 optional (enables drag & drop)

# Run CLI
python pdf_merge.py -FileInput doc1.pdf doc2.pdf -FileOutputName merged.pdf

# Run GUI
python pdf_merge_gui.py
```

### CLI Usage

```bash
# Basic usage (2+ files, order matters!)
python pdf_merge.py -FileInput file1.pdf file2.pdf file3.pdf -FileOutputName merged.pdf

# With spaces in filenames
python pdf_merge.py -FileInput "document one.pdf" "document two.pdf" -FileOutputName combined.pdf

# Help
python pdf_merge.py -h
```

**Arguments:**
| Argument | Required | Description |
|----------|----------|-------------|
| `-FileInput` | Yes | One or more PDF file paths (space-separated) |
| `-FileOutputName` | Yes | Output filename (saved in same folder as first input) |

### GUI Usage

```bash
python pdf_merge_gui.py
```

**Interface guide:**
1. **Add files:** Drag & drop PDFs onto the list, or click **➕ Add Files**
2. **Reorder:** Select a file, use **⬆ Up / ⬇ Down** buttons
3. **Remove:** Select a file, click **➖ Remove**
4. **Output name:** Enter filename (default: `merged.pdf`)
5. **Select Folder:** Optionally select output folder
6. **Merge:** Click **Merge PDFs** — form auto-clears for next batch

**Keyboard shortcuts:**
- `Delete` — Remove selected file
- `Ctrl+A` — Select all (then Delete to clear)

## Building the Windows Executable

Local Build (Windows)

**Prerequisites:**
- Windows 10/11
- Python 3.8+ (from [python.org](https://python.org) or Microsoft Store)
- Git (optional)

**Steps:**

```powershell
# 1. Clone repository
git clone https://github.com/the-jameen/pdf-merge.git
cd pdf-merge

# 2. Create clean virtual environment (avoids bundling unwanted packages)
python -m venv .venv-build
.venv-build\Scripts\activate

# 3. Install ONLY required dependencies
pip install --upgrade pip
pip install pypdf pyinstaller tkinterdnd2

# 4. Build (clean build — removes old artifacts first)
python build_windows.py

# 5. Verify
dist\PDF_Merge.exe
```

**Output:** `dist/PDF_Merge.exe` (~15 MB, standalone)


## Why This Exists

Most PDF tools are bloated, require Acrobat, or upload files to the cloud. This does one thing locally: merges PDFs in the order you choose. That's it.

## License

Distributed under the MIT License. See `LICENSE` for more information.

## ⚠️ Antivirus False Positives

**Windows Defender / Chrome may flag `PDF_Merge.exe` as a virus.**

This is a **false positive** — the exe is built with [PyInstaller](https://pyinstaller.org/) which bundles the Python runtime into a single executable. Heuristic scanners often flag this because:
- It's an unsigned single-file executable
- It self-extracts at runtime (standard PyInstaller behavior)
- No code-signing certificate (costs $100–300/yr)

**To verify authenticity:**
1. Verify the SHA256 checksum matches the release notes
2. Build from source yourself ([instructions](#build-windows-executable))
3. Submit to [Microsoft](https://www.microsoft.com/en-us/wdsi/filesubmission) for re-analysis

We do not code-sign due to certificate costs. The source is fully auditable — you can verify every line.

## Contributing

1. Fork
2. Create feature branch
3. Test on Windows (required for GUI changes)
4. Submit PR

---

**Built with:** Python, `pypdf`, `tkinter` (stdlib), `tkinterdnd2` (optional)