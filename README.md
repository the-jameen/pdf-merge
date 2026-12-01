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
5. **Merge:** Click **Merge PDFs** — form auto-clears for next batch

**Keyboard shortcuts:**
- `Delete` — Remove selected file
- `Ctrl+A` — Select all (then Delete to clear)

## Building the Windows Executable

### Option 1: Automated (GitHub Actions) — Recommended

Free for public repositories. No local Windows machine needed.

1. Push a version tag:
   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```
2. GitHub Actions builds on `windows-latest` runner
3. Release created automatically with `PDF_Merge.exe` + SHA256

### Option 2: Local Build (Windows)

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

### Option 3: Build on Linux/macOS (Cross-compile)

⚠️ **Not supported** — PyInstaller creates platform-specific binaries. You must build on Windows for a Windows `.exe`.

### Build Script Details

`build_windows.py` does:
- Cleans `dist/`, `build/`, `*.spec` before building
- Bundles `pdf_merge.py` (CLI) into the exe
- Uses `--onefile --windowed` for single-file GUI app
- Optional: uses `pdf_merge.ico` if present

**Customize icon:**
1. Add `pdf_merge.ico` (256×256, multi-resolution) to repo root
2. Rebuild — script auto-detects it

## Troubleshooting Build Issues

| Issue | Fix |
|-------|-----|
| **Exe too large (>30 MB)** | Rebuild in clean venv with only `pypdf pyinstaller tkinterdnd2` |
| **Missing DLL errors** | Run on clean Windows VM; PyInstaller bundles runtime |
| **Antivirus flags exe** | False positive; submit to AV vendor; code sign for reputation |
| **Drag & drop not working** | Install `tkinterdnd2`; works on Windows 10/11 |
| **Icon not showing** | Ensure `pdf_merge.ico` is valid multi-res ICO; rebuild |

## Distribution Checklist

- [ ] Test on clean Windows VM (no Python, no dev tools)
- [ ] Verify drag & drop works
- [ ] Verify merge output opens in Edge/Adobe Reader
- [ ] Generate SHA256: `Get-FileHash dist\PDF_Merge.exe -Algorithm SHA256`
- [ ] (Optional) Code sign with EV certificate for SmartScreen
- [ ] Create GitHub Release with exe + checksum

## Project Structure

```
pdf-merge/
├── pdf_merge.py           # CLI entry point
├── pdf_merge_gui.py       # GUI entry point (tkinter)
├── build_windows.py       # PyInstaller build script
├── pdf_merge.ico          # Optional: app icon
├── .github/workflows/     # GitHub Actions CI/CD
├── test_files/            # Ignored (local test PDFs)
├── .gitignore
└── README.md
```

## Why This Exists

Most PDF tools are bloated, require Acrobat, or upload files to the cloud. This does one thing locally: merges PDFs in the order you choose. That's it.

## License

Distributed under the MIT License. See `LICENSE` for more information.

## Contributing

1. Fork
2. Create feature branch
3. Test on Windows (required for GUI changes)
4. Submit PR

---

**Built with:** Python, `pypdf`, `tkinter` (stdlib), `tkinterdnd2` (optional)