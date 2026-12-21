from tkinter import filedialog
import customtkinter as ctk

from core import forms
from gui.components import FilePickerRow


class FormsView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app
        self.entries: dict[str, ctk.CTkEntry] = {}

        ctk.CTkLabel(self, text="PDF Forms", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(self, text="Detect, edit, and save fillable PDF text form fields.", text_color="gray").pack(anchor="w", pady=(0, 14))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(0, 10))
        self.src = FilePickerRow(row, label="Form PDF:", on_select=self.app.update_preview)
        self.src.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(row, text="Load Fields", width=100, command=self._load).pack(side="left")

        self.scroll = ctk.CTkScrollableFrame(self, corner_radius=12, label_text="Fillable Fields")
        self.scroll.pack(fill="both", expand=True, pady=8)

        ctk.CTkButton(self, text="Save Filled Form", command=self._save).pack(anchor="e", pady=(6, 0))

    def _load(self):
        src = self.src.get()
        if not src:
            return
        def on_done(data):
            for w in self.scroll.winfo_children():
                w.destroy()
            self.entries.clear()
            if not data:
                ctk.CTkLabel(self.scroll, text="No fillable text fields found in this PDF.", text_color="gray").pack(anchor="w", padx=10, pady=10)
                return "No fillable fields found."
            for name, val in data.items():
                r = ctk.CTkFrame(self.scroll, fg_color="transparent")
                r.pack(fill="x", padx=8, pady=4)
                ctk.CTkLabel(r, text=name, width=160, anchor="w").pack(side="left")
                ent = ctk.CTkEntry(r)
                ent.insert(0, val)
                ent.pack(side="left", fill="x", expand=True)
                self.entries[name] = ent
            return f"Loaded {len(data)} form field(s)."
        self.app.run_task("Scanning form fields...", lambda: forms.get_form_fields(src), on_done)

    def _save(self):
        src = self.src.get()
        if not src or not self.entries:
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            vals = {k: v.get() for k, v in self.entries.items()}
            self.app.run_task("Saving filled form...", lambda: forms.fill_form_fields(src, out, vals), lambda _: "Form saved successfully.")
