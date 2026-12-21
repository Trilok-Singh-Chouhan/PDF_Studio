from tkinter import filedialog
import customtkinter as ctk

from core import page_management
from gui.components import FilePickerRow


class PageView(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app

        ctk.CTkLabel(self, text="Page Management", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(self, text="Rotate, delete, crop margins, or apply watermarks to pages.", text_color="gray").pack(anchor="w", pady=(0, 14))

        self.src = FilePickerRow(self, on_select=self.app.update_preview)
        self.src.pack(fill="x", pady=(0, 12))

        rot_card = ctk.CTkFrame(self, corner_radius=12)
        rot_card.pack(fill="x", pady=6)
        ctk.CTkLabel(rot_card, text="Rotate All Pages", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=16, pady=12)
        self.rot_opt = ctk.CTkOptionMenu(rot_card, values=["90", "180", "270"], width=90)
        self.rot_opt.pack(side="left", padx=8)
        ctk.CTkButton(rot_card, text="Rotate & Save", command=self._rotate).pack(side="right", padx=16)

        del_card = ctk.CTkFrame(self, corner_radius=12)
        del_card.pack(fill="x", pady=6)
        ctk.CTkLabel(del_card, text="Delete Pages", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=16, pady=12)
        self.del_ent = ctk.CTkEntry(del_card, placeholder_text="e.g. 1, 3, 5", width=180)
        self.del_ent.pack(side="left", padx=8)
        ctk.CTkButton(del_card, text="Delete & Save", command=self._delete).pack(side="right", padx=16)

        crop_card = ctk.CTkFrame(self, corner_radius=12)
        crop_card.pack(fill="x", pady=6)
        ctk.CTkLabel(crop_card, text="Crop Margins (pt)", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=16, pady=12)
        self.crop_l = self._mini_entry(crop_card, "18", "L")
        self.crop_b = self._mini_entry(crop_card, "18", "B")
        self.crop_r = self._mini_entry(crop_card, "18", "R")
        self.crop_t = self._mini_entry(crop_card, "18", "T")
        ctk.CTkButton(crop_card, text="Crop & Save", command=self._crop).pack(side="right", padx=16)

        wm_card = ctk.CTkFrame(self, corner_radius=12)
        wm_card.pack(fill="x", pady=6)
        ctk.CTkLabel(wm_card, text="Watermark / Stamp PDF", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=16, pady=(12, 4))
        self.wm = FilePickerRow(wm_card, label="Watermark:")
        self.wm.pack(fill="x", padx=16, pady=4)
        ctk.CTkButton(wm_card, text="Apply Watermark & Save", command=self._watermark).pack(anchor="e", padx=16, pady=(4, 12))

    def _mini_entry(self, parent, default: str, lbl: str):
        ctk.CTkLabel(parent, text=lbl).pack(side="left", padx=(6, 2))
        ent = ctk.CTkEntry(parent, width=48)
        ent.insert(0, default)
        ent.pack(side="left", padx=2)
        return ent

    def _rotate(self):
        src, out = self.src.get(), filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if src and out:
            ang = int(self.rot_opt.get())
            self.app.run_task(f"Rotating pages by {ang}°...", lambda: page_management.rotate_pages(src, out, ang), lambda n: f"Rotated {n} pages.")

    def _delete(self):
        src, out = self.src.get(), filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if src and out:
            nums = [int(x.strip()) for x in self.del_ent.get().split(",") if x.strip()]
            self.app.run_task("Deleting selected pages...", lambda: page_management.delete_pages(src, out, nums), lambda k: f"Saved PDF with {k} remaining page(s).")

    def _crop(self):
        src, out = self.src.get(), filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if src and out:
            l, b, r, t = float(self.crop_l.get()), float(self.crop_b.get()), float(self.crop_r.get()), float(self.crop_t.get())
            self.app.run_task("Cropping margins...", lambda: page_management.crop_pages(src, out, l, b, r, t), lambda n: f"Cropped {n} page(s).")

    def _watermark(self):
        src, wm, out = self.src.get(), self.wm.get(), filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if src and wm and out:
            self.app.run_task("Applying watermark...", lambda: page_management.apply_watermark(src, wm, out), lambda n: f"Watermarked {n} page(s).")
