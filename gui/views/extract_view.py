from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import extract_export
from gui.components import ViewHeader, SectionCard, FilePickerRow
from gui.theme import (
    MATTE_ESPRESSO, MUTED_BRONZE, SOFT_IVORY,
    CHAMPAGNE_GOLD, BURNISHED_SAND, DEEP_ESPRESSO,
    SEC_BG, SEC_HOVER, SEC_BORDER, SEC_TEXT, FONT_MONO,
)


class ExtractView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        self.app = app

        ViewHeader(
            self,
            "Extract & Export",
            "Extract readable text, embedded images, or file attachments from any PDF.",
        ).pack(fill="x", pady=(0, 18))

        self.src = FilePickerRow(self, on_select=self.app.update_preview)
        self.src.pack(fill="x", pady=(0, 14))

        bar = ctk.CTkFrame(self, fg_color="transparent", border_width=0)
        bar.pack(fill="x", pady=(0, 12))
        ctk.CTkButton(
            bar, text="Extract Text", height=34, width=124,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._extract_text,
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            bar, text="Save .txt", height=34, width=96,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._save_text,
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            bar, text="Extract Images", height=34, width=130,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._extract_images,
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            bar, text="Extract Attachments", height=34, width=155,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._extract_attachments,
        ).pack(side="left")

        box_card = SectionCard(self, title="Extracted Text Preview")
        box_card.pack(fill="both", expand=True)
        self.textbox = ctk.CTkTextbox(
            box_card,
            wrap="word",
            corner_radius=8,
            fg_color=MATTE_ESPRESSO,
            border_width=1,
            border_color=MUTED_BRONZE,
            text_color=SOFT_IVORY,
            font=ctk.CTkFont(family=FONT_MONO, size=12),
        )
        self.textbox.pack(fill="both", expand=True, padx=20, pady=(4, 18))

    def _extract_text(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("Extract", "Please select a Source PDF first.")
            return
        def on_done(txt):
            self.textbox.delete("1.0", "end")
            self.textbox.insert("1.0", txt)
            return f"Extracted {len(txt):,} characters of text."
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
        src = self.src.get()
        if not src:
            messagebox.showwarning("Extract", "Please select a Source PDF first.")
            return
        folder = filedialog.askdirectory()
        if folder:
            self.app.run_task("Extracting images...", lambda: extract_export.extract_images(src, folder), lambda n: f"Extracted {n} image(s).")

    def _extract_attachments(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("Extract", "Please select a Source PDF first.")
            return
        folder = filedialog.askdirectory()
        if folder:
            self.app.run_task("Extracting attachments...", lambda: extract_export.extract_attachments(src, folder), lambda n: f"Extracted {n} attachment(s).")
