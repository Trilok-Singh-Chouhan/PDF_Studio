from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import page_management
from gui.components import ViewHeader, SectionCard, FilePickerRow
from gui.theme import (
    MATTE_ESPRESSO, SOFT_UMBER, MUTED_BRONZE, ELEVATED_BORDER,
    SOFT_IVORY, MUTED_STONE, WARM_ASH,
    CHAMPAGNE_GOLD, BURNISHED_SAND, DEEP_ESPRESSO,
    SEC_BG, SEC_HOVER, SEC_BORDER, SEC_TEXT,
)


class PageView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        self.app = app

        ViewHeader(
            self,
            "Page Management",
            "Rotate, delete specific pages, crop margins (in points), or stamp a watermark PDF.",
        ).pack(fill="x", pady=(0, 18))

        self.src = FilePickerRow(self, on_select=self.app.update_preview)
        self.src.pack(fill="x", pady=(0, 14))

        # Rotate
        rot_card = SectionCard(self)
        rot_card.pack(fill="x", pady=6)
        r_row = ctk.CTkFrame(rot_card, fg_color="transparent", border_width=0)
        r_row.pack(fill="x", padx=20, pady=14)
        ctk.CTkLabel(r_row, text="Rotate All Pages", width=165, anchor="w", font=ctk.CTkFont(size=14, weight="bold"), text_color=SOFT_IVORY).pack(side="left")
        self.rot_opt = ctk.CTkOptionMenu(
            r_row, values=["90", "180", "270"], width=96, height=34,
            fg_color=SOFT_UMBER, button_color=MUTED_BRONZE, button_hover_color=ELEVATED_BORDER, text_color=SOFT_IVORY,
        )
        self.rot_opt.pack(side="left", padx=8)
        ctk.CTkButton(
            r_row, text="Rotate & Save", width=140, height=34,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._rotate,
        ).pack(side="right")

        # Delete
        del_card = SectionCard(self)
        del_card.pack(fill="x", pady=6)
        d_row = ctk.CTkFrame(del_card, fg_color="transparent", border_width=0)
        d_row.pack(fill="x", padx=20, pady=14)
        ctk.CTkLabel(d_row, text="Delete Pages", width=165, anchor="w", font=ctk.CTkFont(size=14, weight="bold"), text_color=SOFT_IVORY).pack(side="left")
        self.del_ent = ctk.CTkEntry(
            d_row, placeholder_text="e.g. 1, 3, 5", width=210, height=34,
            fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY, placeholder_text_color=WARM_ASH,
        )
        self.del_ent.pack(side="left", padx=8)
        ctk.CTkButton(
            d_row, text="Delete & Save", width=140, height=34,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._delete,
        ).pack(side="right")

        # Crop
        crop_card = SectionCard(self)
        crop_card.pack(fill="x", pady=6)
        c_row = ctk.CTkFrame(crop_card, fg_color="transparent", border_width=0)
        c_row.pack(fill="x", padx=20, pady=14)
        ctk.CTkLabel(c_row, text="Crop Margins (pt)", width=165, anchor="w", font=ctk.CTkFont(size=14, weight="bold"), text_color=SOFT_IVORY).pack(side="left")
        self.crop_l = self._mini_entry(c_row, "18", "L")
        self.crop_b = self._mini_entry(c_row, "18", "B")
        self.crop_r = self._mini_entry(c_row, "18", "R")
        self.crop_t = self._mini_entry(c_row, "18", "T")
        ctk.CTkButton(
            c_row, text="Crop & Save", width=140, height=34,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            command=self._crop,
        ).pack(side="right")

        # Watermark
        wm_card = SectionCard(
            self,
            title="Watermark / Stamp PDF",
            subtitle="Overlay page 1 of a watermark PDF onto every page of the source document.",
        )
        wm_card.pack(fill="x", pady=6)
        self.wm = FilePickerRow(wm_card, label="Watermark:")
        self.wm.pack(fill="x", padx=20, pady=(4, 12))
        ctk.CTkButton(
            wm_card, text="Apply Watermark & Save", width=180, height=34,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._watermark,
        ).pack(anchor="e", padx=20, pady=(0, 16))

    def _mini_entry(self, parent, default: str, lbl: str):
        ctk.CTkLabel(parent, text=lbl, text_color=MUTED_STONE, font=ctk.CTkFont(size=12)).pack(side="left", padx=(6, 2))
        ent = ctk.CTkEntry(parent, width=48, height=34, fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY)
        ent.insert(0, default)
        ent.pack(side="left", padx=2)
        return ent

    def _rotate(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("Page Management", "Please select a Source PDF first.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            ang = int(self.rot_opt.get())
            self.app.run_task(f"Rotating pages by {ang}°...", lambda: page_management.rotate_pages(src, out, ang), lambda n: f"Rotated {n} pages.")

    def _delete(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("Page Management", "Please select a Source PDF first.")
            return
        raw = self.del_ent.get().strip()
        if not raw:
            messagebox.showwarning("Page Management", "Enter page numbers to delete (e.g. 1, 3).")
            return
        try:
            nums = [int(x.strip()) for x in raw.split(",") if x.strip()]
        except ValueError:
            messagebox.showwarning("Invalid Pages", "Enter comma-separated whole numbers only.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            self.app.run_task("Deleting selected pages...", lambda: page_management.delete_pages(src, out, nums), lambda k: f"Saved PDF with {k} remaining page(s).")

    def _crop(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("Page Management", "Please select a Source PDF first.")
            return
        try:
            l, b, r, t = float(self.crop_l.get()), float(self.crop_b.get()), float(self.crop_r.get()), float(self.crop_t.get())
        except ValueError:
            messagebox.showwarning("Invalid Margin", "Crop margins must be valid numbers.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            self.app.run_task("Cropping margins...", lambda: page_management.crop_pages(src, out, l, b, r, t), lambda n: f"Cropped {n} page(s).")

    def _watermark(self):
        src, wm = self.src.get(), self.wm.get()
        if not src or not wm:
            messagebox.showwarning("Watermark", "Select both a Source PDF and a Watermark PDF.")
            return
        out = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if out:
            self.app.run_task("Applying watermark...", lambda: page_management.apply_watermark(src, wm, out), lambda n: f"Watermarked {n} page(s).")
