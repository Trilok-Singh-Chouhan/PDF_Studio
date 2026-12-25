from tkinter import filedialog
import customtkinter as ctk

from core import structure
from gui.components import FilePickerRow


class StructureView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app

        ctk.CTkLabel(self, text="Structure & Bookmarks", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(self, text="Inspect outlines/bookmarks, annotations, and add new bookmarks.", text_color="gray").pack(anchor="w", pady=(0, 14))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(0, 10))
        self.src = FilePickerRow(row, on_select=self.app.update_preview)
        self.src.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(row, text="Inspect", width=90, command=self._inspect).pack(side="left")

        add_card = ctk.CTkFrame(self, corner_radius=12)
        add_card.pack(fill="x", pady=6)
        ctk.CTkLabel(add_card, text="Add Bookmark:", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=14, pady=10)
        self.bm_title = ctk.CTkEntry(add_card, placeholder_text="Bookmark title...", width=200)
        self.bm_title.pack(side="left", padx=6)
        ctk.CTkLabel(add_card, text="Page:").pack(side="left", padx=(6, 2))
        self.bm_page = ctk.CTkEntry(add_card, width=55)
        self.bm_page.insert(0, "1")
        self.bm_page.pack(side="left", padx=4)
        ctk.CTkButton(add_card, text="Add & Save", width=100, command=self._add).pack(side="right", padx=14)

        self.output = ctk.CTkTextbox(self, wrap="word", corner_radius=10)
        self.output.pack(fill="both", expand=True, pady=(8, 0))

    def _inspect(self):
        src = self.src.get()
        if not src:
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
        src, out = self.src.get(), filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if src and out:
            title, pg = self.bm_title.get(), int(self.bm_page.get())
            self.app.run_task("Adding bookmark...", lambda: structure.add_bookmark(src, out, title, pg), lambda _: f"Added bookmark '{title}'.")
