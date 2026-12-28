from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import properties
from gui.components import ViewHeader, SectionCard, FilePickerRow
from gui.theme import (
    MATTE_ESPRESSO, MUTED_BRONZE, SOFT_IVORY, MUTED_STONE,
    CHAMPAGNE_GOLD, BURNISHED_SAND, DEEP_ESPRESSO,
)


class PropertiesView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        self.app = app

        ViewHeader(
            self,
            "Properties & Metadata",
            "Inspect and edit embedded PDF document metadata fields.",
        ).pack(fill="x", pady=(0, 18))

        row = ctk.CTkFrame(self, fg_color="transparent", border_width=0)
        row.pack(fill="x", pady=(0, 14))
        self.src = FilePickerRow(row, on_select=self.app.update_preview)
        self.src.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(
            row, text="Load", width=92, height=36,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._load,
        ).pack(side="left")

        card = SectionCard(
            self,
            title="Document Metadata",
            subtitle="Changes are written cleanly to a new PDF copy.",
        )
        card.pack(fill="x")

        self.fields = {}
        for key in ["Title", "Author", "Subject", "Keywords"]:
            r = ctk.CTkFrame(card, fg_color="transparent", border_width=0)
            r.pack(fill="x", padx=20, pady=6)
            ctk.CTkLabel(r, text=f"{key}:", width=96, anchor="w", text_color=MUTED_STONE).pack(side="left")
            ent = ctk.CTkEntry(r, height=36, fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY)
            ent.pack(side="left", fill="x", expand=True)
            self.fields[key] = ent

        ctk.CTkButton(
            card, text="Save Metadata to New PDF", width=210, height=36,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._save,
        ).pack(anchor="e", padx=20, pady=(12, 18))

    def _load(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("Properties", "Please select a Source PDF first.")
            return
        def on_done(data):
            for k, ent in self.fields.items():
                ent.delete(0, "end")
                ent.insert(0, data.get(k, ""))
            return f"Loaded metadata ({data.get('Pages', '?')} pages)."
        self.app.run_task("Reading metadata...", lambda: properties.read_metadata(src), on_done)

    def _save(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("Properties", "Please select a Source PDF first.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            vals = {k: e.get() for k, e in self.fields.items()}
            self.app.run_task(
                "Writing metadata...",
                lambda: properties.write_metadata(src, out, vals["Title"], vals["Author"], vals["Subject"], vals["Keywords"]),
                lambda _: "Metadata saved successfully.",
            )
