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

### CLI
```bash
# Merge any number of files (order matters!)
python pdf_merge.py -FileInput doc1.pdf doc2.pdf doc3.pdf -FileOutputName merged.pdf

# With spaces in filenames
python pdf_merge.py -FileInput "file 1.pdf" "file 2.pdf" -FileOutputName out.pdf
```

### GUI
```bash
python pdf_merge_gui.py
```
- **Drag & drop** PDF files onto the list, or click **➕ Add Files**
- **Reorder** with **⬆ Up / ⬇ Down** buttons
- **Remove** files with **➖ Remove**
- Enter output filename
- Click **Merge PDFs** — form auto-clears for next batch

## Build Windows Executable

On Windows with Python installed:
```bash
pip install pyinstaller pypdf tkinterdnd2
python build_windows.py
```
Produces `dist/PDF_Merge.exe` — a single ~15MB file, no installation required.

### Automated Builds (GitHub Actions)
Push a version tag to trigger automatic Windows builds:
```bash
git tag v1.0.0
git push origin v1.0.0
```
The workflow builds on GitHub's Windows runners (free for public repos) and creates a GitHub Release with the `.exe` and SHA256 checksum.

## Distribution Checklist

- [ ] Add a custom `.ico` icon (replace `--icon NONE` in build script)
- [ ] Test on clean Windows VM (no Python)
- [ ] Code sign the .exe for SmartScreen reputation
- [ ] Create GitHub release with `PDF_Merge.exe` asset

## Why This Exists

Most PDF tools are bloated, require Acrobat, or upload files to the cloud. This does one thing locally: merges PDFs in the order you choose. That's it.

## License

MIT — do whatever you want.