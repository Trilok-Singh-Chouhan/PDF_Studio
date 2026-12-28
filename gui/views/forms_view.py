from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import forms
from gui.components import ViewHeader, FilePickerRow
from gui.theme import (
    MATTE_ESPRESSO, WARM_COCOA, SOFT_UMBER, MUTED_BRONZE,
    SOFT_IVORY, MUTED_STONE, CHAMPAGNE_GOLD, BURNISHED_SAND, DEEP_ESPRESSO,
)


class FormsView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        self.app = app
        self.entries: dict[str, ctk.CTkEntry] = {}

        ViewHeader(
            self,
            "PDF Forms",
            "Auto-detect interactive fillable text form fields, edit values, and save.",
        ).pack(fill="x", pady=(0, 18))

        row = ctk.CTkFrame(self, fg_color="transparent", border_width=0)
        row.pack(fill="x", pady=(0, 14))
        self.src = FilePickerRow(row, label="Form PDF:", on_select=self.app.update_preview)
        self.src.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(
            row, text="Load Fields", width=116, height=36,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._load,
        ).pack(side="left")

        self.scroll = ctk.CTkScrollableFrame(
            self,
            corner_radius=12,
            fg_color=WARM_COCOA,
            border_width=1,
            border_color=MUTED_BRONZE,
            label_text="Fillable Fields",
            label_fg_color=SOFT_UMBER,
            label_text_color=SOFT_IVORY,
        )
        self.scroll.pack(fill="both", expand=True, pady=(0, 12))

        ctk.CTkButton(
            self, text="Save Filled Form", width=164, height=36,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._save,
        ).pack(anchor="e")

    def _load(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("PDF Forms", "Please select a Form PDF first.")
            return
        def on_done(data):
            for w in self.scroll.winfo_children():
                w.destroy()
            self.entries.clear()
            if not data:
                ctk.CTkLabel(
                    self.scroll,
                    text="No fillable text fields found in this PDF.",
                    text_color=MUTED_STONE,
                ).pack(anchor="w", padx=14, pady=14)
                return "No fillable fields found."
            for name, val in data.items():
                r = ctk.CTkFrame(self.scroll, fg_color="transparent", border_width=0)
                r.pack(fill="x", padx=12, pady=5)
                ctk.CTkLabel(r, text=name, width=170, anchor="w", text_color=MUTED_STONE).pack(side="left")
                ent = ctk.CTkEntry(r, height=34, fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY)
                ent.insert(0, val)
                ent.pack(side="left", fill="x", expand=True)
                self.entries[name] = ent
            return f"Loaded {len(data)} form field(s)."
        self.app.run_task("Scanning form fields...", lambda: forms.get_form_fields(src), on_done)

    def _save(self):
        src = self.src.get()
        if not src or not self.entries:
            messagebox.showwarning("PDF Forms", "Load form fields first.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            vals = {k: v.get() for k, v in self.entries.items()}
            self.app.run_task("Saving filled form...", lambda: forms.fill_form_fields(src, out, vals), lambda _: "Form saved successfully.")
