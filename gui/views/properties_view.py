from tkinter import filedialog
import customtkinter as ctk

from core import properties
from gui.components import FilePickerRow


class PropertiesView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app

        ctk.CTkLabel(self, text="Properties & Metadata", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(self, text="Inspect and edit embedded PDF document metadata.", text_color="gray").pack(anchor="w", pady=(0, 14))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(0, 12))
        self.src = FilePickerRow(row, on_select=self.app.update_preview)
        self.src.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(row, text="Load", width=80, command=self._load).pack(side="left")

        card = ctk.CTkFrame(self, corner_radius=12)
        card.pack(fill="x", pady=8)
        self.fields = {}
        for key in ["Title", "Author", "Subject", "Keywords"]:
            r = ctk.CTkFrame(card, fg_color="transparent")
            r.pack(fill="x", padx=16, pady=6)
            ctk.CTkLabel(r, text=f"{key}:", width=90, anchor="w").pack(side="left")
            ent = ctk.CTkEntry(r)
            ent.pack(side="left", fill="x", expand=True)
            self.fields[key] = ent

        ctk.CTkButton(card, text="Save Metadata to New PDF", command=self._save).pack(anchor="e", padx=16, pady=(8, 14))

    def _load(self):
        src = self.src.get()
        if not src:
            return
        def on_done(data):
            for k, ent in self.fields.items():
                ent.delete(0, "end")
                ent.insert(0, data.get(k, ""))
            return f"Loaded metadata ({data.get('Pages', '?')} pages)."
        self.app.run_task("Reading metadata...", lambda: properties.read_metadata(src), on_done)

    def _save(self):
        src, out = self.src.get(), filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if src and out:
            vals = {k: e.get() for k, e in self.fields.items()}
            self.app.run_task(
                "Writing metadata...",
                lambda: properties.write_metadata(src, out, vals["Title"], vals["Author"], vals["Subject"], vals["Keywords"]),
                lambda _: "Metadata saved successfully.",
            )
