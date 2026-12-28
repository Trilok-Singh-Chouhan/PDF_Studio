from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import security
from gui.components import ViewHeader, SectionCard, FilePickerRow
from gui.theme import (
    MATTE_ESPRESSO, MUTED_BRONZE, SOFT_IVORY, MUTED_STONE, WARM_ASH,
    CHAMPAGNE_GOLD, BURNISHED_SAND, DEEP_ESPRESSO,
    SEC_BG, SEC_HOVER, SEC_BORDER, SEC_TEXT,
)


class SecurityView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        self.app = app

        ViewHeader(
            self,
            "Security & Encryption",
            "Protect PDFs with AES-256 encryption or unlock password-protected documents.",
        ).pack(fill="x", pady=(0, 18))

        self.src = FilePickerRow(self, on_select=self.app.update_preview)
        self.src.pack(fill="x", pady=(0, 14))

        card = SectionCard(
            self,
            title="AES-256 Password Protection",
            subtitle="Enter a strong password to encrypt a new copy, or enter the existing password to decrypt.",
        )
        card.pack(fill="x")

        ctk.CTkLabel(card, text="Password:", text_color=MUTED_STONE, font=ctk.CTkFont(size=12)).pack(anchor="w", padx=20, pady=(6, 4))
        self.pw_entry = ctk.CTkEntry(
            card, show="*", placeholder_text="Enter password...", width=360, height=36,
            fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY, placeholder_text_color=WARM_ASH,
        )
        self.pw_entry.pack(anchor="w", padx=20, pady=(0, 14))

        btns = ctk.CTkFrame(card, fg_color="transparent", border_width=0)
        btns.pack(anchor="w", padx=20, pady=(0, 18))
        ctk.CTkButton(
            btns, text="Encrypt & Save", width=148, height=36,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._encrypt,
        ).pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            btns, text="Decrypt & Save", width=148, height=36,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._decrypt,
        ).pack(side="left")

    def _encrypt(self):
        src, pw = self.src.get(), self.pw_entry.get()
        if not src or not pw:
            messagebox.showwarning("Security", "Select a PDF and enter a password.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            self.app.run_task("Encrypting PDF (AES-256)...", lambda: security.encrypt_pdf(src, out, pw), lambda _: "PDF encrypted successfully.")

    def _decrypt(self):
        src, pw = self.src.get(), self.pw_entry.get()
        if not src:
            messagebox.showwarning("Security", "Select a PDF first.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            def on_done(ok):
                if not ok:
                    messagebox.showerror("Security", "Incorrect password.")
                    return "Decryption failed: wrong password."
                return "PDF decrypted successfully."
            self.app.run_task("Decrypting PDF...", lambda: security.decrypt_pdf(src, out, pw), on_done)
