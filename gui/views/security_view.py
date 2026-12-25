from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import security
from gui.components import FilePickerRow


class SecurityView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app

        ctk.CTkLabel(self, text="Security & Encryption", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(self, text="Protect PDFs with AES-256 encryption or decrypt locked files.", text_color="gray").pack(anchor="w", pady=(0, 14))

        self.src = FilePickerRow(self, on_select=self.app.update_preview)
        self.src.pack(fill="x", pady=(0, 14))

        card = ctk.CTkFrame(self, corner_radius=12)
        card.pack(fill="x", pady=8)
        ctk.CTkLabel(card, text="AES-256 Password Protection", font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=16, pady=(14, 8))

        self.pw_entry = ctk.CTkEntry(card, show="*", placeholder_text="Enter password...", width=320)
        self.pw_entry.pack(anchor="w", padx=16, pady=6)

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(anchor="w", padx=16, pady=(8, 16))
        ctk.CTkButton(btns, text="🔒 Encrypt & Save", command=self._encrypt).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btns, text="🔓 Decrypt & Save", fg_color="gray30", command=self._decrypt).pack(side="left")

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
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            def on_done(ok):
                if not ok:
                    messagebox.showerror("Security", "Incorrect password.")
                    return "Decryption failed: wrong password."
                return "PDF decrypted successfully."
            self.app.run_task("Decrypting PDF...", lambda: security.decrypt_pdf(src, out, pw), on_done)
