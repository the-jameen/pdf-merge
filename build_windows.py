#!/usr/bin/env python3
"""
Build script for creating a standalone Windows executable (.exe) using PyInstaller.
Run this on Windows to create the distributable.
"""

import subprocess
import sys
import shutil
import os
from pathlib import Path


def get_version(script_dir):
    """Get version from git tag, fallback to date."""
    try:
        result = subprocess.run(
            ["git", "describe", "--tags", "--always"],
            capture_output=True, text=True, cwd=script_dir
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception:
        pass

    from datetime import date
    return f"dev-{date.today().isoformat()}"


def build():
    script_dir = Path(__file__).parent
    gui_script = script_dir / "pdf_merge_gui.py"
    cli_script = script_dir / "pdf_merge.py"

    if not gui_script.exists():
        print("Error: pdf_merge_gui.py not found")
        return 1

    # Get version
    version = get_version(script_dir)
    print(f"Building version: {version}")

    # Write version.txt for the GUI to read at runtime
    version_file = script_dir / "version.txt"
    version_file.write_text(version)
    print(f"Written version.txt: {version}")

    # Force clean: remove all build artifacts first
    for path in [script_dir / "dist", script_dir / "build", script_dir / "PDF_Merge.spec"]:
        if path.exists():
            if path.is_dir():
                shutil.rmtree(path, ignore_errors=True)
            else:
                path.unlink(missing_ok=True)
        print(f"Cleaned: {path}")

    print("Building PDF Merge executable...")
    print(f"Source: {gui_script}")

    # PyInstaller command - windowed for production
    # Icon: use pdf_merge.ico if present, otherwise no icon
    icon_arg = "--icon=pdf_merge.ico" if (script_dir / "pdf_merge.ico").exists() else "--icon=NONE"

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "PDF_Merge",
        "--onefile",           # Single executable
        "--windowed",          # No console window (GUI app)
        "--clean",             # Clean cache
        "--noconfirm",         # Overwrite output
        icon_arg,              # Icon for EXE file (Windows Explorer)
        "--add-data", f"{cli_script}{os.pathsep}.",      # Include CLI module
        "--add-data", f"{version_file}{os.pathsep}.",    # Include version.txt
        "--add-data", f"{script_dir / 'pdf_merge.ico'}{os.pathsep}.",  # Include ICO for runtime window icon
        str(gui_script),
    ]

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(result.stdout)
        print("Build successful!")
        print(f"Executable: {script_dir / 'dist' / 'PDF_Merge.exe'}")
        return 0
    except subprocess.CalledProcessError as e:
        print("Build failed!")
        print(e.stdout)
        print(e.stderr)
        return 1
    except FileNotFoundError:
        print("Error: PyInstaller not installed. Run: pip install pyinstaller")
        return 1
    finally:
        # Clean up version.txt after build
        if version_file.exists():
            version_file.unlink(missing_ok=True)


if __name__ == "__main__":
    import os
    sys.exit(build())