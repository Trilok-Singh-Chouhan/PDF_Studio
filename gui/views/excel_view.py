import threading
from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import pdf_to_excel
from gui.components import ViewHeader, SectionCard, FilePickerRow
from gui.theme import (
    MATTE_ESPRESSO, SOFT_UMBER, MUTED_BRONZE, ELEVATED_BORDER,
    SOFT_IVORY, MUTED_STONE, WARM_ASH,
    CHAMPAGNE_GOLD, BURNISHED_SAND, DEEP_ESPRESSO,
    MUTED_SAGE, DUSTY_TERRACOTTA,
    SEC_BG, SEC_HOVER, SEC_BORDER, SEC_TEXT, FONT_MONO,
)


class ExcelView(ctk.CTkFrame):
    """High-volume streaming PDF to Excel (.xlsx) / CSV converter view."""

    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", border_width=0, **kwargs)
        self.app = app
        self._cancel_event: threading.Event | None = None

        ViewHeader(
            self,
            "PDF to Excel (High Volume)",
            "Stream massive page counts (50k, 100k, 500k, 1M+ pages) directly to Excel or CSV with low RAM.",
        ).pack(fill="x", pady=(0, 18))

        self.src = FilePickerRow(self, on_select=self.app.update_preview)
        self.src.pack(fill="x", pady=(0, 14))

        opts = SectionCard(
            self,
            title="Export Settings",
            subtitle="Uses openpyxl write-only streaming and automatic worksheet sharding.",
        )
        opts.pack(fill="x", pady=(0, 12))

        r1 = ctk.CTkFrame(opts, fg_color="transparent", border_width=0)
        r1.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(r1, text="Output Format:", width=155, anchor="w", text_color=MUTED_STONE).pack(side="left")
        self.fmt_var = ctk.StringVar(value="Excel (.xlsx)")
        ctk.CTkOptionMenu(
            r1, values=["Excel (.xlsx)", "CSV (.csv) — No Row Limit"], variable=self.fmt_var,
            width=240, height=34, fg_color=SOFT_UMBER, button_color=MUTED_BRONZE,
            button_hover_color=ELEVATED_BORDER, text_color=SOFT_IVORY,
        ).pack(side="left", padx=6)

        r2 = ctk.CTkFrame(opts, fg_color="transparent", border_width=0)
        r2.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(r2, text="Row Mode:", width=155, anchor="w", text_color=MUTED_STONE).pack(side="left")
        self.mode_var = ctk.StringVar(value="One row per line")
        ctk.CTkOptionMenu(
            r2, values=["One row per line", "One row per page"], variable=self.mode_var,
            width=240, height=34, fg_color=SOFT_UMBER, button_color=MUTED_BRONZE,
            button_hover_color=ELEVATED_BORDER, text_color=SOFT_IVORY,
        ).pack(side="left", padx=6)

        r3 = ctk.CTkFrame(opts, fg_color="transparent", border_width=0)
        r3.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(r3, text="Max rows / sheet:", width=155, anchor="w", text_color=MUTED_STONE).pack(side="left")
        self.rows_per_sheet = ctk.CTkEntry(r3, width=130, height=34, fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY)
        self.rows_per_sheet.insert(0, "1000000")
        self.rows_per_sheet.pack(side="left", padx=6)
        ctk.CTkLabel(r3, text="Auto-creates Data_2, Data_3… (Excel limit: 1,048,576)", text_color=WARM_ASH, font=ctk.CTkFont(size=11)).pack(side="left", padx=6)

        r4 = ctk.CTkFrame(opts, fg_color="transparent", border_width=0)
        r4.pack(fill="x", padx=20, pady=(5, 18))
        ctk.CTkLabel(r4, text="Split file every N rows:", width=155, anchor="w", text_color=MUTED_STONE).pack(side="left")
        self.split_rows = ctk.CTkEntry(r4, width=130, height=34, fg_color=MATTE_ESPRESSO, border_color=MUTED_BRONZE, text_color=SOFT_IVORY)
        self.split_rows.insert(0, "0")
        self.split_rows.pack(side="left", padx=6)
        ctk.CTkLabel(r4, text="0 = single .xlsx workbook with multiple sheets", text_color=WARM_ASH, font=ctk.CTkFont(size=11)).pack(side="left", padx=6)

        # Progress Card
        prog = SectionCard(self, title="Conversion Progress")
        prog.pack(fill="x", pady=(0, 14))
        self.prog_label = ctk.CTkLabel(
            prog, text="Ready to convert.", font=ctk.CTkFont(family=FONT_MONO, size=12), text_color=MUTED_STONE,
        )
        self.prog_label.pack(anchor="w", padx=20, pady=(4, 8))
        self.prog_bar = ctk.CTkProgressBar(prog, height=8, fg_color=MUTED_BRONZE, progress_color=CHAMPAGNE_GOLD)
        self.prog_bar.set(0)
        self.prog_bar.pack(fill="x", padx=20, pady=(0, 18))

        # Action Buttons
        btns = ctk.CTkFrame(self, fg_color="transparent", border_width=0)
        btns.pack(fill="x")
        self.start_btn = ctk.CTkButton(
            btns, text="Start Conversion", width=168, height=36,
            fg_color=CHAMPAGNE_GOLD, hover_color=BURNISHED_SAND, border_color=CHAMPAGNE_GOLD, text_color=DEEP_ESPRESSO,
            command=self._start,
        )
        self.start_btn.pack(side="left", padx=(0, 10))
        self.cancel_btn = ctk.CTkButton(
            btns, text="Cancel", width=110, height=36,
            fg_color=SEC_BG, hover_color=SEC_HOVER, border_width=1, border_color=SEC_BORDER, text_color=SEC_TEXT,
            state="disabled", command=self._cancel,
        )
        self.cancel_btn.pack(side="left")

    def _start(self):
        src = self.src.get()
        if not src:
            messagebox.showwarning("PDF to Excel", "Please select a Source PDF first.")
            return

        is_csv = self.fmt_var.get().startswith("CSV")
        mode = "one_row_per_page" if "page" in self.mode_var.get().lower() else "one_row_per_line"

        try:
            rps = int(self.rows_per_sheet.get().strip())
            split_n = int(self.split_rows.get().strip())
        except ValueError:
            messagebox.showwarning("Invalid Number", "Max rows per sheet and Split rows must be whole numbers.")
            return

        ext = ".csv" if is_csv else ".xlsx"
        ftypes = [("CSV Files", "*.csv")] if is_csv else [("Excel Files", "*.xlsx")]
        out = filedialog.asksaveasfilename(defaultextension=ext, filetypes=ftypes)
        if not out:
            return

        self._cancel_event = threading.Event()
        self.start_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.prog_bar.set(0)
        self.prog_label.configure(text="Starting streaming conversion...", text_color=CHAMPAGNE_GOLD)

        def on_progress(page_num, total_pages, total_rows, file_idx):
            ratio = page_num / total_pages if total_pages else 0
            msg = f"Page {page_num:,} / {total_pages:,}  |  Rows written: {total_rows:,}  |  Part: {file_idx}"
            self.after(0, lambda: (self.prog_bar.set(ratio), self.prog_label.configure(text=msg)))

        def worker():
            try:
                if is_csv:
                    res = pdf_to_excel.convert_pdf_to_csv(src, out, mode=mode, progress_callback=on_progress, cancel_event=self._cancel_event)
                else:
                    res = pdf_to_excel.convert_pdf_to_excel(
                        src, out, mode=mode, rows_per_sheet=rps, split_files_by_rows=split_n,
                        progress_callback=on_progress, cancel_event=self._cancel_event,
                    )
                self.after(0, lambda r=res: self._finish(r))
            except Exception as exc:
                self.after(0, lambda e=exc: self._fail(e))

        threading.Thread(target=worker, daemon=True).start()

    def _cancel(self):
        if self._cancel_event:
            self._cancel_event.set()
            self.prog_label.configure(text="Cancelling safely after current page...", text_color=MUTED_STONE)

    def _finish(self, res: dict):
        self.start_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        status = "Cancelled" if res.get("cancelled") else "Completed"
        summary = f"{status}: {res['pages_processed']:,} pages → {res['total_rows']:,} rows across {len(res['files_created'])} file(s)."
        self.prog_label.configure(text=summary, text_color=MUTED_SAGE if status == "Completed" else MUTED_STONE)
        self.app.set_status(summary, level="ok")
        messagebox.showinfo("PDF to Excel", summary)

    def _fail(self, exc: Exception):
        self.start_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.prog_label.configure(text=f"Error: {exc}", text_color=DUSTY_TERRACOTTA)
        self.app.set_status(f"Error: {exc}", level="error")
        messagebox.showerror("PDF to Excel Error", str(exc))
