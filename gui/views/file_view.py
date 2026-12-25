import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import file_management
from gui.components import FilePickerRow


class FileView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app
        self.merge_files: list[str] = []

        ctk.CTkLabel(self, text="File Management", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(self, text="Merge multiple PDFs or split documents by page, range, or chunks.", text_color="gray").pack(anchor="w", pady=(0, 14))

        merge_card = ctk.CTkFrame(self, corner_radius=12)
        merge_card.pack(fill="x", pady=8)
        ctk.CTkLabel(merge_card, text="Merge PDFs", font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=16, pady=(12, 6))

        self.listbox = tk.Listbox(merge_card, height=5, bg="#1f2937", fg="#f3f4f6", selectbackground="#2563eb", relief="flat", bd=4)
        self.listbox.pack(fill="x", padx=16, pady=4)

        m_btns = ctk.CTkFrame(merge_card, fg_color="transparent")
        m_btns.pack(fill="x", padx=16, pady=(6, 12))
        ctk.CTkButton(m_btns, text="+ Add PDFs", width=110, command=self._add_files).pack(side="left", padx=(0, 6))
        ctk.CTkButton(m_btns, text="↑ Up", width=70, fg_color="gray30", command=lambda: self._move(-1)).pack(side="left", padx=4)
        ctk.CTkButton(m_btns, text="↓ Down", width=70, fg_color="gray30", command=lambda: self._move(1)).pack(side="left", padx=4)
        ctk.CTkButton(m_btns, text="Clear", width=75, fg_color="gray30", command=self._clear).pack(side="left", padx=4)
        ctk.CTkButton(m_btns, text="Merge & Save", width=130, command=self._merge).pack(side="right")

        split_card = ctk.CTkFrame(self, corner_radius=12)
        split_card.pack(fill="x", pady=8)
        ctk.CTkLabel(split_card, text="Split PDF", font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=16, pady=(12, 6))

        self.src_picker = FilePickerRow(split_card, on_select=self.app.update_preview)
        self.src_picker.pack(fill="x", padx=16, pady=6)

        row = ctk.CTkFrame(split_card, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(6, 14))
        ctk.CTkButton(row, text="Split Every Page", command=self._split_all).pack(side="left", padx=(0, 12))

        ctk.CTkLabel(row, text="Range:").pack(side="left", padx=4)
        self.r_start = ctk.CTkEntry(row, width=50)
        self.r_start.insert(0, "1")
        self.r_start.pack(side="left", padx=2)
        ctk.CTkLabel(row, text="to").pack(side="left", padx=2)
        self.r_end = ctk.CTkEntry(row, width=50)
        self.r_end.insert(0, "2")
        self.r_end.pack(side="left", padx=2)
        ctk.CTkButton(row, text="Extract", width=85, command=self._split_range).pack(side="left", padx=(6, 14))

        ctk.CTkLabel(row, text="Chunk:").pack(side="left", padx=4)
        self.chunk_ent = ctk.CTkEntry(row, width=50)
        self.chunk_ent.insert(0, "2")
        self.chunk_ent.pack(side="left", padx=2)
        ctk.CTkButton(row, text="Split", width=75, command=self._split_chunks).pack(side="left", padx=6)

    def _add_files(self):
        paths = filedialog.askopenfilenames(filetypes=[("PDF Files", "*.pdf")])
        for p in paths:
            self.merge_files.append(p)
            self.listbox.insert(tk.END, p)
        if paths:
            self.app.update_preview(paths[0])

    def _move(self, delta: int):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        new_idx = idx + delta
        if 0 <= new_idx < len(self.merge_files):
            self.merge_files[idx], self.merge_files[new_idx] = self.merge_files[new_idx], self.merge_files[idx]
            item = self.listbox.get(idx)
            self.listbox.delete(idx)
            self.listbox.insert(new_idx, item)
            self.listbox.selection_set(new_idx)

    def _clear(self):
        self.merge_files.clear()
        self.listbox.delete(0, tk.END)

    def _merge(self):
        if len(self.merge_files) < 2:
            messagebox.showwarning("Merge PDFs", "Please add at least 2 PDF files.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if not out:
            return
        self.app.run_task(
            f"Merging {len(self.merge_files)} PDFs...",
            lambda: file_management.merge_pdfs(list(self.merge_files), out),
            lambda pages: f"Merged {len(self.merge_files)} files ({pages} pages).",
        )

    def _split_all(self):
        src = self.src_picker.get()
        folder = filedialog.askdirectory()
        if src and folder:
            self.app.run_task(
                "Splitting into individual pages...",
                lambda: file_management.split_into_individual_pages(src, folder),
                lambda n: f"Split into {n} individual PDF files.",
            )

    def _split_range(self):
        src = self.src_picker.get()
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if src and out:
            try:
                s, e = int(self.r_start.get().strip()), int(self.r_end.get().strip())
            except ValueError:
                messagebox.showwarning("Invalid Range", "Please enter valid whole numbers for Range.")
                return
            self.app.run_task(
                f"Extracting pages {s}-{e}...",
                lambda: file_management.split_by_range(src, out, s, e),
                lambda n: f"Extracted {n} page(s) to {out}.",
            )

    def _split_chunks(self):
        src = self.src_picker.get()
        if not src:
            messagebox.showwarning("Split PDF", "Please select a Source PDF first.")
            return
        raw = self.chunk_ent.get().strip()
        if not raw.isdigit() or int(raw) < 1:
            messagebox.showwarning("Invalid Chunk Size", "Please enter a positive whole number (e.g., 5 or 10) in the Chunk box.")
            return
        folder = filedialog.askdirectory()
        if folder:
            c = int(raw)
            self.app.run_task(
                f"Splitting into chunks of {c}...",
                lambda: file_management.split_into_chunks(src, folder, c),
                lambda n: f"Created {n} chunk PDF file(s).",
            )
