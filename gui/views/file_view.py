import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import file_management
from gui.components import ViewHeader, SectionCard, FilePickerRow
from gui.theme import (
    MATTE_ESPRESSO, MUTED_BRONZE, SOFT_IVORY, MUTED_STONE,
    CHAMPAGNE_GOLD, BURNISHED_SAND, DEEP_ESPRESSO,
    SEC_BG, SEC_HOVER, SEC_BORDER, SEC_TEXT,
    LIST_BG, LIST_FG, LIST_SEL_BG, LIST_SEL_FG, FONT_MONO,
)


class FileView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        self.app = app
        self.merge_files: list[str] = []

        ViewHeader(
            self,
            "File Management",
            "Merge multiple PDFs in custom order or split documents by page, range, or fixed chunks.",
        ).pack(fill="x", pady=(0, 18))

        # ---- Merge Card ----
        merge_card = SectionCard(
            self,
            title="Merge PDFs",
            subtitle="Add two or more PDFs, reorder them, and combine into a single document.",
        )
        merge_card.pack(fill="x", pady=(0, 14))

        list_wrap = ctk.CTkFrame(
            merge_card,
            corner_radius=8,
            fg_color=LIST_BG,
            border_width=1,
            border_color=MUTED_BRONZE,
        )
        list_wrap.pack(fill="x", padx=20, pady=(4, 10))

        self.listbox = tk.Listbox(
            list_wrap,
            height=5,
            bg=LIST_BG,
            fg=LIST_FG,
            selectbackground=LIST_SEL_BG,
            selectforeground=LIST_SEL_FG,
            highlightthickness=0,
            relief="flat",
            bd=6,
            font=(FONT_MONO, 10),
        )
        self.listbox.pack(fill="x", padx=2, pady=2)

        m_btns = ctk.CTkFrame(merge_card, fg_color="transparent", border_width=0)
        m_btns.pack(fill="x", padx=20, pady=(2, 18))

        ctk.CTkButton(
            m_btns, text="+ Add PDFs", width=112, height=34,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._add_files,
        ).pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            m_btns, text="↑ Up", width=72, height=34,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=lambda: self._move(-1),
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            m_btns, text="↓ Down", width=72, height=34,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=lambda: self._move(1),
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            m_btns, text="Clear", width=72, height=34,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._clear,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            m_btns, text="Merge & Save", width=140, height=34,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._merge,
        ).pack(side="right")

        # ---- Split Card ----
        split_card = SectionCard(
            self,
            title="Split PDF",
            subtitle="Export every page individually, extract a page range, or split into chunks.",
        )
        split_card.pack(fill="x", pady=(0, 6))

        self.src_picker = FilePickerRow(split_card, on_select=self.app.update_preview)
        self.src_picker.pack(fill="x", padx=20, pady=(4, 14))

        row = ctk.CTkFrame(split_card, fg_color="transparent", border_width=0)
        row.pack(fill="x", padx=20, pady=(0, 18))

        ctk.CTkButton(
            row, text="Split Every Page", height=34,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._split_all,
        ).pack(side="left", padx=(0, 18))

        ctk.CTkLabel(row, text="Range:", text_color=MUTED_STONE, font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 4))
        self.r_start = ctk.CTkEntry(row, width=54, height=34, fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY)
        self.r_start.insert(0, "1")
        self.r_start.pack(side="left", padx=2)
        ctk.CTkLabel(row, text="to", text_color=MUTED_STONE).pack(side="left", padx=4)
        self.r_end = ctk.CTkEntry(row, width=54, height=34, fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY)
        self.r_end.insert(0, "2")
        self.r_end.pack(side="left", padx=2)
        ctk.CTkButton(
            row, text="Extract", width=86, height=34,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._split_range,
        ).pack(side="left", padx=(6, 18))

        ctk.CTkLabel(row, text="Chunk:", text_color=MUTED_STONE, font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 4))
        self.chunk_ent = ctk.CTkEntry(row, width=54, height=34, fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY)
        self.chunk_ent.insert(0, "2")
        self.chunk_ent.pack(side="left", padx=2)
        ctk.CTkButton(
            row, text="Split", width=74, height=34,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._split_chunks,
        ).pack(side="left", padx=6)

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
        if not src:
            messagebox.showwarning("Split PDF", "Please select a Source PDF first.")
            return
        folder = filedialog.askdirectory()
        if folder:
            self.app.run_task(
                "Splitting into individual pages...",
                lambda: file_management.split_into_individual_pages(src, folder),
                lambda n: f"Split into {n} individual PDF files.",
            )

    def _split_range(self):
        src = self.src_picker.get()
        if not src:
            messagebox.showwarning("Split PDF", "Please select a Source PDF first.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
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
