#!/usr/bin/env python3
"""
PDF Merge GUI - Drag-and-drop interface for merging multiple PDFs.
Built with tkinter (stdlib only) for zero external dependencies.
"""

import sys
import os
from pathlib import Path
from tkinter import (
    Tk, Label, Button, Entry, StringVar, filedialog,
    messagebox, Frame, DISABLED, NORMAL, Listbox, END, SINGLE
)
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    HAS_DND = True
except ImportError:
    HAS_DND = False

# Import the merge logic
sys.path.insert(0, str(Path(__file__).parent))
from pdf_merge import merge_pdfs


def get_version():
    """Get version from version.txt (set by build) or git tag, fallback to date."""
    # Determine base path: PyInstaller extracts to sys._MEIPASS, dev uses __file__
    if getattr(sys, 'frozen', False):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).parent

    # 1. Check version.txt (created by build script)
    version_file = base_path / "version.txt"
    if version_file.exists():
        return version_file.read_text().strip()

    # 2. Try git describe (for development)
    try:
        import subprocess
        result = subprocess.run(
            ["git", "describe", "--tags", "--always"],
            capture_output=True, text=True, cwd=base_path
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception:
        pass

    # 3. Fallback: date-based
    from datetime import date
    return f"dev-{date.today().isoformat()}"


def get_resource_path(filename):
    """Get path to bundled resource (works in dev and PyInstaller)."""
    if getattr(sys, 'frozen', False):
        return Path(sys._MEIPASS) / filename
    return Path(__file__).parent / filename


class PDFMergeApp:
    BUILD_VERSION = get_version()

    def __init__(self, root):
        self.root = root
        self.root.title(f"PDF Merge {self.BUILD_VERSION}")
        self.root.geometry("560x520")
        self.root.resizable(True, True)
        self.root.minsize(520, 480)

        # Set window icon
        self.set_window_icon()

        # Center window
        self.center_window()

        # State: list of file paths in merge order
        self.files = []

        # Build UI using grid for reliable layout
        self.build_ui()

        # Enable drag-and-drop if available
        if HAS_DND:
            self.enable_drag_drop()

    def set_window_icon(self):
        """Set the window icon from pdf_merge.ico if present."""
        icon_path = get_resource_path("pdf_merge.ico")
        if icon_path.exists():
            try:
                self.root.iconbitmap(str(icon_path))
            except Exception:
                pass  # Icon loading failed silently

    def center_window(self):
        self.root.update_idletasks()
        w = 560
        h = 520
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def build_ui(self):
        # Use grid on root
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(2, weight=1)  # file list expands

        row = 0
        # Title
        title = Label(self.root, text=f"PDF Merge {self.BUILD_VERSION}", font=("Segoe UI", 18, "bold"))
        title.grid(row=row, column=0, pady=(20, 5), sticky="ew")
        row += 1

        subtitle = Label(self.root, text="Drag & drop PDF files here, or use buttons below",
                         font=("Segoe UI", 9), fg="#666")
        subtitle.grid(row=row, column=0, pady=(0, 10), sticky="ew")
        row += 1

        # File list area (expands)
        list_frame = Frame(self.root)
        list_frame.grid(row=row, column=0, sticky="nsew", padx=30, pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        row += 1

        # Listbox with scrollbar
        from tkinter import Scrollbar
        self.file_listbox = Listbox(
            list_frame,
            font=("Segoe UI", 10),
            selectmode=SINGLE,
            activestyle="none",
            bg="white",
            fg="#333",
            selectbackground="#0066cc",
            selectforeground="white",
            borderwidth=1,
            relief="solid"
        )
        self.file_listbox.grid(row=0, column=0, sticky="nsew")

        scrollbar = Scrollbar(list_frame, orient="vertical", command=self.file_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.file_listbox.config(yscrollcommand=scrollbar.set)

        # Buttons row
        btn_frame = Frame(self.root)
        btn_frame.grid(row=row, column=0, sticky="ew", padx=30, pady=(0, 10))
        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)
        btn_frame.columnconfigure(2, weight=1)
        btn_frame.columnconfigure(3, weight=1)
        row += 1

        self.add_btn = Button(btn_frame, text="➕ Add Files",
                               font=("Segoe UI", 9, "bold"),
                               bg="#0066cc", fg="white",
                               activebackground="#0052a3",
                               activeforeground="white",
                               cursor="hand2",
                               command=self.add_files)
        self.add_btn.grid(row=0, column=0, sticky="ew", padx=(0, 3))

        self.remove_btn = Button(btn_frame, text="➖ Remove",
                                  font=("Segoe UI", 9),
                                  bg="#f0f0f0", fg="#333",
                                  activebackground="#e0e0e0",
                                  cursor="hand2",
                                  command=self.remove_selected,
                                  state=DISABLED)
        self.remove_btn.grid(row=0, column=1, sticky="ew", padx=3)

        self.up_btn = Button(btn_frame, text="⬆ Up",
                              font=("Segoe UI", 9),
                              bg="#f0f0f0", fg="#333",
                              activebackground="#e0e0e0",
                              cursor="hand2",
                              command=self.move_up,
                              state=DISABLED)
        self.up_btn.grid(row=0, column=2, sticky="ew", padx=3)

        self.down_btn = Button(btn_frame, text="⬇ Down",
                                font=("Segoe UI", 9),
                                bg="#f0f0f0", fg="#333",
                                activebackground="#e0e0e0",
                                cursor="hand2",
                                command=self.move_down,
                                state=DISABLED)
        self.down_btn.grid(row=0, column=3, sticky="ew", padx=(3, 0))

        # Bind listbox selection
        self.file_listbox.bind("<<ListboxSelect>>", self.on_selection_change)
        self.file_listbox.bind("<Double-Button-1>", lambda e: self.add_files())

        # Output location
        out_frame = Frame(self.root)
        out_frame.grid(row=row, column=0, sticky="ew", padx=30, pady=(10, 5))
        out_frame.columnconfigure(0, weight=1)
        out_frame.columnconfigure(1, weight=0)

        Label(out_frame, text="Output folder:", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w")
        self.output_dir_var = StringVar(value="")  # Empty = use first file's folder
        self.output_dir_entry = Entry(out_frame, textvariable=self.output_dir_var,
                                       font=("Segoe UI", 10))
        self.output_dir_entry.grid(row=1, column=0, sticky="ew", pady=(3, 0))
        self.browse_dir_btn = Button(out_frame, text="Browse", font=("Segoe UI", 8),
                                      command=self.browse_output_dir, width=8, cursor="hand2")
        self.browse_dir_btn.grid(row=1, column=1, padx=(5, 0), pady=(3, 0))

        Label(out_frame, text="Output filename:", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.output_var = StringVar(value="merged.pdf")
        self.output_entry = Entry(out_frame, textvariable=self.output_var,
                                   font=("Segoe UI", 10))
        self.output_entry.grid(row=3, column=0, sticky="ew", pady=(3, 0))
        row += 1

        # Merge button - prominent
        self.merge_btn = Button(self.root, text="Merge PDFs",
                                 font=("Segoe UI", 11, "bold"),
                                 bg="#0066cc", fg="white",
                                 activebackground="#0052a3",
                                 activeforeground="white",
                                 cursor="hand2",
                                 command=self.merge,
                                 height=2, state=DISABLED)
        self.merge_btn.grid(row=row, column=0, sticky="ew", padx=30, pady=(15, 5))
        row += 1

        # Clear button
        self.clear_btn = Button(self.root, text="🗑  CLEAR ALL",
                                 font=("Segoe UI", 10, "bold"),
                                 bg="#cc0000", fg="white",
                                 activebackground="#aa0000",
                                 activeforeground="white",
                                 cursor="hand2",
                                 command=self.clear_all,
                                 height=1, bd=2, relief="raised")
        self.clear_btn.grid(row=row, column=0, sticky="ew", padx=30, pady=(0, 15))
        row += 1

        # Status
        self.status_var = StringVar(value="Add PDF files to begin")
        self.status_label = Label(self.root, textvariable=self.status_var,
                       font=("Segoe UI", 9), fg="#333", bg="#f0f0f0",
                       anchor="w", padx=10, pady=5)
        self.status_label.grid(row=row, column=0, sticky="ew", padx=30, pady=(0, 10))
        row += 1

        # Hint
        hint_text = "💡 Files merged in list order (top → bottom). Drag to reorder not supported — use ↑/↓ buttons."
        if not HAS_DND:
            hint_text += "  (Install tkinterdnd2 for drag & drop: pip install tkinterdnd2)"
        Label(self.root, text=hint_text, font=("Segoe UI", 7), fg="#999").grid(row=row, column=0, pady=(0, 10))

    def enable_drag_drop(self):
        """Enable drag-and-drop on the listbox and window."""
        self.root.drop_target_register(DND_FILES)
        self.root.dnd_bind('<<Drop>>', self.on_drop)
        self.file_listbox.drop_target_register(DND_FILES)
        self.file_listbox.dnd_bind('<<Drop>>', self.on_drop)

    def on_drop(self, event):
        """Handle dropped files."""
        files = self.root.tk.splitlist(event.data)
        pdf_files = [f for f in files if f.lower().endswith('.pdf')]

        if not pdf_files:
            self.show_status("Dropped file(s) not PDF", error=True)
            return

        added = 0
        for f in pdf_files:
            if f not in self.files:
                self.files.append(f)
                self.file_listbox.insert(END, Path(f).name)
                added += 1

        if added:
            self.update_ui_state()
            self.show_status(f"Added {added} file(s)")

    def browse_output_dir(self):
        """Open folder picker for output directory."""
        initial_dir = Path(self.files[0]).parent if self.files else Path.home()
        dir_path = filedialog.askdirectory(
            title="Select output folder",
            initialdir=initial_dir
        )
        if dir_path:
            self.output_dir_var.set(dir_path)
            self.show_status(f"Output folder: {dir_path}")

    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="Select PDF files to merge",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if paths:
            added = 0
            for f in paths:
                if f not in self.files:
                    self.files.append(f)
                    self.file_listbox.insert(END, Path(f).name)
                    added += 1
            if added:
                self.update_ui_state()
                self.show_status(f"Added {added} file(s)")

    def remove_selected(self):
        selection = self.file_listbox.curselection()
        if selection:
            idx = selection[0]
            removed = self.files.pop(idx)
            self.file_listbox.delete(idx)
            self.update_ui_state()
            self.show_status(f"Removed: {Path(removed).name}")

    def move_up(self):
        selection = self.file_listbox.curselection()
        if selection and selection[0] > 0:
            idx = selection[0]
            # Swap in list
            self.files[idx], self.files[idx-1] = self.files[idx-1], self.files[idx]
            # Swap in listbox
            name = self.file_listbox.get(idx)
            self.file_listbox.delete(idx)
            self.file_listbox.insert(idx-1, name)
            self.file_listbox.selection_clear(0, END)
            self.file_listbox.selection_set(idx-1)
            self.file_listbox.see(idx-1)
            self.update_ui_state()

    def move_down(self):
        selection = self.file_listbox.curselection()
        if selection and selection[0] < len(self.files) - 1:
            idx = selection[0]
            # Swap in list
            self.files[idx], self.files[idx+1] = self.files[idx+1], self.files[idx]
            # Swap in listbox
            name = self.file_listbox.get(idx)
            self.file_listbox.delete(idx)
            self.file_listbox.insert(idx+1, name)
            self.file_listbox.selection_clear(0, END)
            self.file_listbox.selection_set(idx+1)
            self.file_listbox.see(idx+1)
            self.update_ui_state()

    def on_selection_change(self, event):
        self.update_ui_state()

    def update_ui_state(self):
        has_files = len(self.files) > 0
        has_selection = bool(self.file_listbox.curselection())
        can_merge = len(self.files) >= 2

        self.remove_btn.config(state=NORMAL if has_selection else DISABLED)
        self.up_btn.config(state=NORMAL if has_selection and self.file_listbox.curselection()[0] > 0 else DISABLED)
        self.down_btn.config(state=NORMAL if has_selection and self.file_listbox.curselection()[0] < len(self.files) - 1 else DISABLED)
        self.merge_btn.config(state=NORMAL if can_merge else DISABLED)

        # Update status
        if len(self.files) == 0:
            self.status_var.set("Add PDF files to begin")
        elif len(self.files) == 1:
            self.status_var.set("Add at least one more file to merge")
        else:
            self.status_var.set(f"{len(self.files)} files ready to merge")

    def clear_all(self):
        """Reset all inputs for a new merge."""
        self.files.clear()
        self.file_listbox.delete(0, END)
        self.output_var.set("merged.pdf")
        self.output_dir_var.set("")
        self.update_ui_state()
        self.show_status("Ready for next merge")

    def show_status(self, msg, error=False):
        self.status_var.set(msg)
        if error:
            self.status_label.config(bg="#ffe0e0", fg="#cc0000")
        else:
            self.status_label.config(bg="#e0ffe0", fg="#006600")
        self.root.after(3000, lambda: self.status_label.config(bg="#f0f0f0", fg="#333"))

    def merge(self):
        if len(self.files) < 2:
            messagebox.showerror("Error", "Please add at least 2 PDF files")
            return

        output_name = self.output_var.get().strip()
        if not output_name:
            messagebox.showerror("Error", "Please enter an output filename")
            return

        if not output_name.lower().endswith('.pdf'):
            output_name += '.pdf'

        # Get output directory (optional - uses first file's folder if empty)
        output_dir = self.output_dir_var.get().strip()
        if output_dir:
            output_dir = Path(output_dir)
            if not output_dir.exists():
                messagebox.showerror("Error", f"Output folder does not exist: {output_dir}")
                return
        else:
            output_dir = None  # Will use first file's folder

        # Disable UI during merge
        self.merge_btn.config(state=DISABLED, text="Merging...")
        self.root.config(cursor="watch")
        self.root.update()

        try:
            output_path = merge_pdfs(
                [Path(f) for f in self.files],
                output_name,
                output_dir
            )
            self.show_status(f"✓ Merged {len(self.files)} files! Saved to: {output_path}")
            messagebox.showinfo("Success",
                f"PDFs merged successfully!\n\n{len(self.files)} files merged.\n\nSaved to:\n{output_path}")
            # Auto-clear for next merge
            self.clear_all()
        except Exception as e:
            self.show_status(f"Error: {e}", error=True)
            messagebox.showerror("Merge Failed", str(e))
        finally:
            self.merge_btn.config(state=NORMAL, text="Merge PDFs")
            self.root.config(cursor="")


def main():
    if HAS_DND:
        root = TkinterDnD.Tk()
    else:
        root = Tk()

    # Windows: set app ID for taskbar icon grouping
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PDFMerge.GUI.1")
        except Exception:
            pass

    app = PDFMergeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()