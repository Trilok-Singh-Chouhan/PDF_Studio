import logging
from tkinter import messagebox
import customtkinter as ctk

from utils.threading_utils import run_in_background
from gui.components import PreviewCard
from gui.views.file_view import FileView
from gui.views.page_view import PageView
from gui.views.extract_view import ExtractView
from gui.views.excel_view import ExcelView
from gui.views.security_view import SecurityView
from gui.views.properties_view import PropertiesView
from gui.views.forms_view import FormsView
from gui.views.structure_view import StructureView


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class PDFStudioProApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PDF Studio Pro v2.1.0 — Desktop PDF Workbench")
        self.geometry("1160x720")
        self.minsize(980, 620)
        self.logger = logging.getLogger("pdf_studio_pro")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---- Sidebar ----
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(self.sidebar, text="PDF Studio Pro", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(22, 2))
        ctk.CTkLabel(self.sidebar, text="Capstone Edition v2.1.0", font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(0, 18))

        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        nav_items = [
            ("file", "File Management", FileView),
            ("page", "Page Management", PageView),
            ("extract", "Extract & Export", ExtractView),
            ("excel", "PDF to Excel", ExcelView),
            ("security", "Security", SecurityView),
            ("properties", "Properties", PropertiesView),
            ("forms", "PDF Forms", FormsView),
            ("structure", "Structure", StructureView),
        ]

        # ---- Main Container ----
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=20, pady=18)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        # ---- Right Preview Panel ----
        self.right_panel = ctk.CTkFrame(self, width=220, fg_color="transparent")
        self.right_panel.grid(row=0, column=2, sticky="ns", padx=(0, 16), pady=18)
        self.preview_card = PreviewCard(self.right_panel)
        self.preview_card.pack(fill="x", pady=(0, 12))

        self.views = {}
        for key, label, view_cls in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                height=38,
                anchor="w",
                fg_color="transparent",
                hover_color=("gray80", "gray25"),
                command=lambda k=key: self.show_view(k),
            )
            btn.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[key] = btn
            self.views[key] = view_cls(self.content, app=self)

        # Theme switcher
        theme_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        theme_frame.pack(side="bottom", fill="x", padx=16, pady=16)
        ctk.CTkLabel(theme_frame, text="Theme:", font=ctk.CTkFont(size=12)).pack(side="left")
        self.theme_menu = ctk.CTkOptionMenu(
            theme_frame,
            values=["Dark", "Light", "System"],
            width=100,
            command=lambda m: ctk.set_appearance_mode(m.lower()),
        )
        self.theme_menu.pack(side="right")

        # ---- Status Bar ----
        self.status_bar = ctk.CTkFrame(self, height=32, corner_radius=0)
        self.status_bar.grid(row=1, column=1, columnspan=2, sticky="ew")
        self.status_label = ctk.CTkLabel(self.status_bar, text="Ready", font=ctk.CTkFont(size=12))
        self.status_label.pack(side="left", padx=14, pady=4)
        self.progress = ctk.CTkProgressBar(self.status_bar, width=160, mode="indeterminate")

        self.show_view("file")

    def show_view(self, key: str):
        for k, v in self.views.items():
            v.grid_forget()
            self.nav_buttons[k].configure(fg_color="transparent")
        self.views[key].grid(row=0, column=0, sticky="nsew")
        self.nav_buttons[key].configure(fg_color=("gray75", "#1f538d"))

    def update_preview(self, path: str):
        self.preview_card.show_pdf(path)

    def set_status(self, text: str):
        self.status_label.configure(text=text)
        self.logger.info(text)

    def run_task(self, start_msg: str, target, on_success_msg):
        self.set_status(start_msg)
        self.progress.pack(side="right", padx=14, pady=6)
        self.progress.start()

        def handle_success(result):
            self.progress.stop()
            self.progress.pack_forget()
            msg = on_success_msg(result) if callable(on_success_msg) else str(on_success_msg)
            self.set_status(msg)
            messagebox.showinfo("Done", msg)

        def handle_error(exc: Exception):
            self.progress.stop()
            self.progress.pack_forget()
            self.logger.error(str(exc))
            self.set_status(f"Error: {exc}")
            messagebox.showerror("Error", str(exc))

        run_in_background(target, on_success=handle_success, on_error=handle_error, widget=self)
