from tkinter import filedialog
import customtkinter as ctk

try:
    import pypdfium2 as pdfium
    from PIL import Image
    HAS_PREVIEW = True
except Exception:
    HAS_PREVIEW = False


class FilePickerRow(ctk.CTkFrame):
    """Reusable PDF file selector with label, entry, and browse button."""
    def __init__(self, master, label: str = "Source PDF:", on_select=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.on_select = on_select

        ctk.CTkLabel(self, text=label, width=95, anchor="w").pack(side="left", padx=(0, 8))
        self.entry = ctk.CTkEntry(self, placeholder_text="Select a PDF file...")
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(self, text="Browse", width=90, command=self._browse).pack(side="left")

    def _browse(self):
        path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if path:
            self.set(path)
            if self.on_select:
                self.on_select(path)

    def get(self) -> str:
        return self.entry.get().strip()

    def set(self, path: str):
        self.entry.delete(0, "end")
        self.entry.insert(0, path)


class PreviewCard(ctk.CTkFrame):
    """Renders a live thumbnail of page 1 using pypdfium2 if available."""
    def __init__(self, master, **kwargs):
        super().__init__(master, corner_radius=12, **kwargs)
        ctk.CTkLabel(self, text="Document Preview", font=ctk.CTkFont(size=13, weight="bold")).pack(pady=(10, 4))
        self.img_label = ctk.CTkLabel(self, text="No PDF selected", width=180, height=230)
        self.img_label.pack(padx=12, pady=6)
        self.info_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=11), text_color="gray")
        self.info_label.pack(pady=(0, 10))
        self._current_ctk_img = None

    def show_pdf(self, path: str):
        if not path:
            self.img_label.configure(image=None, text="No PDF selected")
            self.info_label.configure(text="")
            return
        if not HAS_PREVIEW:
            self.img_label.configure(image=None, text="Install pypdfium2\n& Pillow for\nlive previews")
            self.info_label.configure(text=path.split("/")[-1].split("\\")[-1])
            return
        try:
            doc = pdfium.PdfDocument(path)
            num_pages = len(doc)
            page = doc[0]
            bitmap = page.render(scale=0.5)
            pil_img = bitmap.to_pil()
            pil_img.thumbnail((180, 230))
            self._current_ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
            self.img_label.configure(image=self._current_ctk_img, text="")
            self.info_label.configure(text=f"{num_pages} page(s)")
            doc.close()
        except Exception as e:
            self.img_label.configure(image=None, text="Preview unavailable")
            self.info_label.configure(text=str(e)[:40])
