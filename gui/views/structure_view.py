from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import structure
from gui.components import ViewHeader, SectionCard, FilePickerRow
from gui.theme import (
    MATTE_ESPRESSO, MUTED_BRONZE, SOFT_IVORY, MUTED_STONE, WARM_ASH,
    CHAMPAGNE_GOLD, BURNISHED_SAND, DEEP_ESPRESSO,
    SEC_BG, SEC_HOVER, SEC_BORDER, SEC_TEXT, FONT_MONO,
)


class StructureView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        self.app = app

        ViewHeader(
            self,
            "Structure & Bookmarks",
            "Inspect outlines/bookmarks, annotations, and add new bookmarks to any page.",
        ).pack(fill="x", pady=(0, 18))

        row = ctk.CTkFrame(self, fg_color="transparent", border_width=0)
        row.pack(fill="x", pady=(0, 12))
        self.src = FilePickerRow(row, on_select=self.app.update_preview)
        self.src.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(
            row, text="Inspect", width=96, height=36,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._inspect,
        ).pack(side="left")

        add_card = SectionCard(self)
        add_card.pack(fill="x", pady=(0, 12))
        a_row = ctk.CTkFrame(add_card, fg_color="transparent", border_width=0)
        a_row.pack(fill="x", padx=20, pady=12)
        ctk.CTkLabel(a_row, text="Add Bookmark:", font=ctk.CTkFont(size=14, weight="bold"), text_color=SOFT_IVORY).pack(side="left", padx=(0, 10))
        self.bm_title = ctk.CTkEntry(
            a_row, placeholder_text="Bookmark title...", width=230, height=34,
            fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY, placeholder_text_color=WARM_ASH,
        )
        self.bm_title.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(a_row, text="Page:", text_color=MUTED_STONE).pack(side="left", padx=(0, 4))
        self.bm_page = ctk.CTkEntry(a_row, width=58, height=34, fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY)
        self.bm_page.insert(0, "1")
        self.bm_page.pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            a_row, text="Add & Save", width=116, height=34,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._add,
        ).pack(side="right")

        out_card = SectionCard(self, title="Document Outline & Annotations")
        out_card.pack(fill="both", expand=True)
        self.output = ctk.CTkTextbox(
            out_card,
            wrap="word",
            corner_radius=8,
            fg_color=MATTE_ESPRESSO,
            border_width=1,
            border_color=MUTED_BRONZE,
            text_color=SOFT_IVORY,
            font=ctk.CTkFont(family=FONT_MONO, size=12),
        )
        self.output.pack(fill="both", expand=True, padx=20, pady=(4, 18))

    def _inspect(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("Structure", "Please select a Source PDF first.")
            return
        def task():
            return structure.get_bookmarks(src), structure.list_annotations(src)
        def on_done(res):
            bms, annots = res
            self.output.delete("1.0", "end")
            self.output.insert("end", "=== BOOKMARKS / OUTLINE ===\n")
            self.output.insert("end", "\n".join(bms) if bms else "(None)")
            self.output.insert("end", "\n\n=== ANNOTATIONS ===\n")
            self.output.insert("end", "\n".join(annots) if annots else "(None)")
            return f"Found {len(bms)} bookmark(s) and {len(annots)} annotation(s)."
        self.app.run_task("Inspecting PDF structure...", task, on_done)

    def _add(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("Structure", "Please select a Source PDF first.")
            return
        title = self.bm_title.get().strip()
        if not title:
            messagebox.showwarning("Structure", "Enter a bookmark title.")
            return
        try:
            pg = int(self.bm_page.get().strip())
        except ValueError:
            messagebox.showwarning("Structure", "Page number must be a whole number.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            self.app.run_task("Adding bookmark...", lambda: structure.add_bookmark(src, out, title, pg), lambda _: f"Added bookmark '{title}'.")
