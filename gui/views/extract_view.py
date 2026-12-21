from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import extract_export
from gui.components import FilePickerRow


class ExtractView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app

        ctk.CTkLabel(self, text="Extract & Export", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(self, text="Extract text, embedded images, or file attachments from any PDF.", text_color="gray").pack(anchor="w", pady=(0, 14))

        self.src = FilePickerRow(self, on_select=self.app.update_preview)
        self.src.pack(fill="x", pady=(0, 10))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", pady=6)
        ctk.CTkButton(bar, text="Extract Text", command=self._extract_text).pack(side="left", padx=(0, 6))
        ctk.CTkButton(bar, text="Save .txt", fg_color="gray30", command=self._save_text).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Extract Images", command=self._extract_images).pack(side="left", padx=6)
        ctk.CTkButton(bar, text="Extract Attachments", command=self._extract_attachments).pack(side="left", padx=6)

        self.textbox = ctk.CTkTextbox(self, wrap="word", corner_radius=10)
        self.textbox.pack(fill="both", expand=True, pady=(8, 0))

    def _extract_text(self):
        src = self.src.get()
        if not src:
            return
        def on_done(txt):
            self.textbox.delete("1.0", "end")
            self.textbox.insert("1.0", txt)
            return f"Extracted {len(txt)} characters of text."
        self.app.run_task("Extracting text...", lambda: extract_export.extract_text(src), on_done)

    def _save_text(self):
        txt = self.textbox.get("1.0", "end").strip()
        if not txt:
            messagebox.showwarning("Export", "Extract text first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(txt)
            self.app.set_status(f"Saved text to {path}")

    def _extract_images(self):
        src, folder = self.src.get(), filedialog.askdirectory()
        if src and folder:
            self.app.run_task("Extracting images...", lambda: extract_export.extract_images(src, folder), lambda n: f"Extracted {n} image(s).")

    def _extract_attachments(self):
        src, folder = self.src.get(), filedialog.askdirectory()
        if src and folder:
            self.app.run_task("Extracting attachments...", lambda: extract_export.extract_attachments(src, folder), lambda n: f"Extracted {n} attachment(s).")
