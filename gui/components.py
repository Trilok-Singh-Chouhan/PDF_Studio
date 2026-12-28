from pathlib import Path
from tkinter import filedialog
import customtkinter as ctk

from gui.theme import (
    MATTE_ESPRESSO,
    WARM_COCOA,
    SOFT_UMBER,
    MUTED_BRONZE,
    ELEVATED_BORDER,
    SOFT_IVORY,
    MUTED_STONE,
    WARM_ASH,
    CHAMPAGNE_GOLD,
    BURNISHED_SAND,
    DEEP_ESPRESSO,
    SEC_BG,
    SEC_HOVER,
    SEC_BORDER,
    SEC_TEXT,
    FONT_DISPLAY,
    FONT_MONO,
)

try:
    import pypdfium2 as pdfium
    from PIL import Image
    HAS_PREVIEW = True
except Exception:
    HAS_PREVIEW = False


class ViewHeader(ctk.CTkFrame):
    """Consistent page title + subtitle + hairline divider across all views."""

    def __init__(self, master, title: str, subtitle: str, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(family=FONT_DISPLAY, size=24, weight="bold"),
            text_color=SOFT_IVORY,
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            self,
            text=subtitle,
            font=ctk.CTkFont(size=13),
            text_color=MUTED_STONE,
            anchor="w",
        ).pack(anchor="w", pady=(2, 12))
        divider = ctk.CTkFrame(self, height=1, fg_color=MUTED_BRONZE, border_width=0, corner_radius=0)
        divider.pack(fill="x")


class SectionCard(ctk.CTkFrame):
    """Standard Matte Velvet card with 1px hairline border and optional title."""

    def __init__(self, master, title: str | None = None, subtitle: str | None = None, **kwargs):
        super().__init__(
            master,
            corner_radius=12,
            fg_color=WARM_COCOA,
            border_width=1,
            border_color=MUTED_BRONZE,
            **kwargs,
        )
        if title:
            hdr = ctk.CTkFrame(self, fg_color="transparent", border_width=0)
            hdr.pack(fill="x", padx=20, pady=(16, 8 if not subtitle else 2))
            ctk.CTkLabel(
                hdr,
                text=title,
                font=ctk.CTkFont(family=FONT_DISPLAY, size=14, weight="bold"),
                text_color=SOFT_IVORY,
            ).pack(anchor="w")
            if subtitle:
                ctk.CTkLabel(
                    hdr,
                    text=subtitle,
                    font=ctk.CTkFont(size=12),
                    text_color=MUTED_STONE,
                ).pack(anchor="w", pady=(1, 4))


class FilePickerRow(ctk.CTkFrame):
    """Unified file-selector row with Matte Velvet entry and Champagne Gold button."""

    def __init__(self, master, label: str = "Source PDF:", on_select=None, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        self.on_select = on_select

        ctk.CTkLabel(
            self,
            text=label,
            width=96,
            anchor="w",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=MUTED_STONE,
        ).pack(side="left", padx=(0, 8))

        self.entry = ctk.CTkEntry(
            self,
            height=36,
            placeholder_text="Select a PDF file...",
            placeholder_text_color=WARM_ASH,
            fg_color=MATTE_ESPRESSO,
            border_color=MUTED_BRONZE,
            text_color=SOFT_IVORY,
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            self,
            text="Browse",
            width=92,
            height=36,
            corner_radius=8,
            fg_color=SEC_BG,
            hover_color=SEC_HOVER,
            border_width=1,
            border_color=SEC_BORDER,
            text_color=SEC_TEXT,
            command=self._browse,
        ).pack(side="left")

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
    """Right-hand live document preview card with metadata summary."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            corner_radius=12,
            fg_color=WARM_COCOA,
            border_width=1,
            border_color=MUTED_BRONZE,
            **kwargs,
        )
        ctk.CTkLabel(
            self,
            text="DOCUMENT PREVIEW",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=CHAMPAGNE_GOLD,
        ).pack(anchor="w", padx=16, pady=(16, 10))

        self.thumb_box = ctk.CTkFrame(
            self,
            width=196,
            height=248,
            corner_radius=8,
            fg_color=MATTE_ESPRESSO,
            border_width=1,
            border_color=MUTED_BRONZE,
        )
        self.thumb_box.pack(padx=16, pady=(0, 12))
        self.thumb_box.pack_propagate(False)

        self.img_label = ctk.CTkLabel(
            self.thumb_box,
            text="No PDF selected",
            font=ctk.CTkFont(size=12),
            text_color=WARM_ASH,
        )
        self.img_label.pack(expand=True, fill="both", padx=6, pady=6)

        self.name_label = ctk.CTkLabel(
            self,
            text="—",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=SOFT_IVORY,
            wraplength=196,
            justify="left",
            anchor="w",
        )
        self.name_label.pack(fill="x", padx=16, pady=(0, 2))

        self.info_label = ctk.CTkLabel(
            self,
            text="Select a file to inspect",
            font=ctk.CTkFont(family=FONT_MONO, size=11),
            text_color=MUTED_STONE,
            anchor="w",
        )
        self.info_label.pack(fill="x", padx=16, pady=(0, 16))
        self._current_ctk_img = None

    def show_pdf(self, path: str):
        if not path:
            self.img_label.configure(image=None, text="No PDF selected")
            self.name_label.configure(text="—")
            self.info_label.configure(text="Select a file to inspect")
            return

        p = Path(path)
        short_name = p.name if len(p.name) <= 30 else p.name[:27] + "..."
        self.name_label.configure(text=short_name)

        try:
            size_kb = p.stat().st_size / 1024
            size_str = f"{size_kb:.1f} KB" if size_kb < 1024 else f"{size_kb / 1024:.2f} MB"
        except Exception:
            size_str = ""

        if not HAS_PREVIEW:
            self.img_label.configure(image=None, text="Install pypdfium2\n& Pillow for\nlive previews")
            self.info_label.configure(text=size_str or "Preview disabled")
            return

        try:
            doc = pdfium.PdfDocument(path)
            num_pages = len(doc)
            page = doc[0]
            bitmap = page.render(scale=0.5)
            pil_img = bitmap.to_pil()
            pil_img.thumbnail((182, 232))
            self._current_ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
            self.img_label.configure(image=self._current_ctk_img, text="")
            self.info_label.configure(text=f"{num_pages:,} page(s)  •  {size_str}" if size_str else f"{num_pages:,} page(s)")
            doc.close()
        except Exception:
            self.img_label.configure(image=None, text="Preview unavailable")
            self.info_label.configure(text=size_str or "Encrypted or invalid")
