import logging
from pathlib import Path
from tkinter import messagebox
import customtkinter as ctk

from utils.threading_utils import run_in_background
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
    MUTED_SAGE,
    DUSTY_TERRACOTTA,
    FONT_DISPLAY,
    FONT_MONO,
)
from gui.components import PreviewCard
from gui.views.file_view import FileView
from gui.views.page_view import PageView
from gui.views.extract_view import ExtractView
from gui.views.excel_view import ExcelView
from gui.views.security_view import SecurityView
from gui.views.properties_view import PropertiesView
from gui.views.forms_view import FormsView
from gui.views.structure_view import StructureView


THEME_PATH = str(Path(__file__).resolve().parent / "matte_velvet_theme.json")
ICON_PATH = Path(__file__).resolve().parent.parent / "pdf_studio.ico"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme(THEME_PATH)


class PDFStudioProApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PDF Studio Pro v2.2.1 — Desktop PDF Workbench")
        self.geometry("1220x760")
        self.minsize(1040, 650)
        self.configure(fg_color=MATTE_ESPRESSO)
        if ICON_PATH.exists():
            try:
                self.iconbitmap(str(ICON_PATH))
            except Exception:
                pass

        self.logger = logging.getLogger("pdf_studio_pro")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---- Sidebar (30% Warm Cocoa) ----
        self.sidebar = ctk.CTkFrame(
            self,
            width=236,
            corner_radius=0,
            fg_color=WARM_COCOA,
            border_width=1,
            border_color=MUTED_BRONZE,
        )
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Brand Header
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent", border_width=0)
        brand.pack(fill="x", padx=18, pady=(22, 18))

        mark = ctk.CTkLabel(
            brand,
            text="PS",
            width=36,
            height=36,
            corner_radius=8,
            fg_color=CHAMPAGNE_GOLD,
            text_color=DEEP_ESPRESSO,
            font=ctk.CTkFont(family=FONT_DISPLAY, size=14, weight="bold"),
        )
        mark.pack(side="left", padx=(0, 12))

        brand_txt = ctk.CTkFrame(brand, fg_color="transparent", border_width=0)
        brand_txt.pack(side="left", fill="x")
        ctk.CTkLabel(
            brand_txt,
            text="PDF Studio Pro",
            font=ctk.CTkFont(family=FONT_DISPLAY, size=16, weight="bold"),
            text_color=SOFT_IVORY,
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            brand_txt,
            text="v2.2.1  •  Desktop PDF Workbench",
            font=ctk.CTkFont(family=FONT_MONO, size=10),
            text_color=MUTED_STONE,
            anchor="w",
        ).pack(anchor="w")

        # Main workspace container (middle column)
        self.content = ctk.CTkFrame(self, fg_color="transparent", border_width=0)
        self.content.grid(row=0, column=1, sticky="nsew", padx=24, pady=22)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        # Right preview column
        self.right_panel = ctk.CTkFrame(self, width=236, fg_color="transparent", border_width=0)
        self.right_panel.grid(row=0, column=2, sticky="ns", padx=(0, 20), pady=22)
        self.preview_card = PreviewCard(self.right_panel)
        self.preview_card.pack(fill="x", pady=(0, 12))

        # Quick Info Tip card under Preview
        tip_card = ctk.CTkFrame(
            self.right_panel,
            corner_radius=12,
            fg_color=WARM_COCOA,
            border_width=1,
            border_color=MUTED_BRONZE,
        )
        tip_card.pack(fill="x")
        ctk.CTkLabel(
            tip_card,
            text="WORKSPACE",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=CHAMPAGNE_GOLD,
        ).pack(anchor="w", padx=16, pady=(12, 4))
        ctk.CTkLabel(
            tip_card,
            text="All PDF processing runs offline in background threads. Your files never leave this device.",
            font=ctk.CTkFont(size=12),
            text_color=MUTED_STONE,
            wraplength=196,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=16, pady=(0, 14))

        # Grouped Navigation
        nav_groups = [
            ("DOCUMENTS", [
                ("file", "File Management", FileView),
                ("page", "Page Management", PageView),
                ("extract", "Extract & Export", ExtractView),
                ("excel", "PDF to Excel", ExcelView),
            ]),
            ("SECURITY & TOOLS", [
                ("security", "Security", SecurityView),
                ("properties", "Properties", PropertiesView),
                ("forms", "PDF Forms", FormsView),
                ("structure", "Structure", StructureView),
            ]),
        ]

        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self.views: dict[str, ctk.CTkFrame] = {}

        nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", border_width=0)
        nav_frame.pack(fill="x", padx=12, pady=(0, 8))
        nav_frame.grid_columnconfigure(0, weight=1)

        r_idx = 0
        for group_label, items in nav_groups:
            ctk.CTkLabel(
                nav_frame,
                text=group_label,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=WARM_ASH,
                anchor="w",
            ).grid(row=r_idx, column=0, sticky="ew", padx=8, pady=(14, 4))
            r_idx += 1

            for key, label, view_cls in items:
                btn = ctk.CTkButton(
                    nav_frame,
                    text=label,
                    height=38,
                    corner_radius=8,
                    anchor="w",
                    font=ctk.CTkFont(size=13, weight="normal"),
                    fg_color="transparent",
                    border_width=0,
                    text_color=MUTED_STONE,
                    hover_color=SOFT_UMBER,
                    command=lambda k=key: self.show_view(k),
                )
                btn.grid(row=r_idx, column=0, sticky="ew", pady=2)
                r_idx += 1
                self.nav_buttons[key] = btn
                self.views[key] = view_cls(self.content, app=self)

        # Theme Switcher pinned at bottom
        bottom_box = ctk.CTkFrame(
            self.sidebar,
            corner_radius=10,
            fg_color=MATTE_ESPRESSO,
            border_width=1,
            border_color=MUTED_BRONZE,
        )
        bottom_box.pack(side="bottom", fill="x", padx=14, pady=16)

        ctk.CTkLabel(
            bottom_box,
            text="Theme",
            font=ctk.CTkFont(size=12),
            text_color=MUTED_STONE,
        ).pack(side="left", padx=(12, 6), pady=8)

        self.theme_menu = ctk.CTkOptionMenu(
            bottom_box,
            values=["Dark", "Light", "System"],
            width=96,
            height=28,
            fg_color=SOFT_UMBER,
            button_color=MUTED_BRONZE,
            button_hover_color=ELEVATED_BORDER,
            text_color=SOFT_IVORY,
            command=lambda m: ctk.set_appearance_mode(m.lower()),
        )
        self.theme_menu.pack(side="right", padx=8, pady=6)

        # ---- Bottom Status Bar ----
        self.status_bar = ctk.CTkFrame(
            self,
            height=36,
            corner_radius=0,
            fg_color=WARM_COCOA,
            border_width=1,
            border_color=MUTED_BRONZE,
        )
        self.status_bar.grid(row=1, column=1, columnspan=2, sticky="ew")

        self.status_dot = ctk.CTkLabel(
            self.status_bar,
            text="●",
            font=ctk.CTkFont(size=11),
            text_color=MUTED_SAGE,
        )
        self.status_dot.pack(side="left", padx=(16, 6), pady=4)

        self.status_label = ctk.CTkLabel(
            self.status_bar,
            text="Ready",
            font=ctk.CTkFont(size=12),
            text_color=MUTED_STONE,
        )
        self.status_label.pack(side="left", pady=4)

        self.progress = ctk.CTkProgressBar(
            self.status_bar,
            width=180,
            height=6,
            mode="indeterminate",
            fg_color=MUTED_BRONZE,
            progress_color=CHAMPAGNE_GOLD,
        )

        self.show_view("file")
        self.sidebar.lift()

    def show_view(self, key: str):
        for k, v in self.views.items():
            v.grid_forget()
            self.nav_buttons[k].configure(
                fg_color="transparent",
                border_width=0,
                text_color=MUTED_STONE,
                font=ctk.CTkFont(size=13, weight="normal"),
            )
        self.views[key].grid(row=0, column=0, sticky="nsew")
        self.nav_buttons[key].configure(
            fg_color=SOFT_UMBER,
            border_width=1,
            border_color=CHAMPAGNE_GOLD,
            text_color=SOFT_IVORY,
            font=ctk.CTkFont(size=13, weight="bold"),
        )

    def update_preview(self, path: str):
        self.preview_card.show_pdf(path)

    def set_status(self, text: str, level: str = "ok"):
        color = MUTED_SAGE if level == "ok" else (CHAMPAGNE_GOLD if level == "busy" else DUSTY_TERRACOTTA)
        self.status_dot.configure(text_color=color)
        self.status_label.configure(text=text)
        self.logger.info(text)

    def run_task(self, start_msg: str, target, on_success_msg):
        self.set_status(start_msg, level="busy")
        self.progress.pack(side="right", padx=16, pady=6)
        self.progress.start()

        def handle_success(result):
            self.progress.stop()
            self.progress.pack_forget()
            msg = on_success_msg(result) if callable(on_success_msg) else str(on_success_msg)
            self.set_status(msg, level="ok")
            messagebox.showinfo("Done", msg)

        def handle_error(exc: Exception):
            self.progress.stop()
            self.progress.pack_forget()
            self.logger.error(str(exc))
            self.set_status(f"Error: {exc}", level="error")
            messagebox.showerror("Error", str(exc))

        run_in_background(target, on_success=handle_success, on_error=handle_error, widget=self)
