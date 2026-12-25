import threading
from tkinter import filedialog, messagebox
import customtkinter as ctk

from core import pdf_to_excel
from gui.components import FilePickerRow


class ExcelView(ctk.CTkFrame):
    """High-volume streaming PDF to Excel (.xlsx) / CSV converter view."""

    def __init__(self, master, app, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app
        self._cancel_event: threading.Event | None = None

        ctk.CTkLabel(self, text="PDF to Excel (High Volume)", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(
            self,
            text="Stream unlimited pages (50k, 100k, 500k, 1M+ pages) directly to Excel or CSV with low RAM.",
            text_color="gray",
        ).pack(anchor="w", pady=(0, 14))

        self.src = FilePickerRow(self, on_select=self.app.update_preview)
        self.src.pack(fill="x", pady=(0, 12))

        opts = ctk.CTkFrame(self, corner_radius=12)
        opts.pack(fill="x", pady=6)
        ctk.CTkLabel(opts, text="Export Settings", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=16, pady=(12, 8))

        r1 = ctk.CTkFrame(opts, fg_color="transparent")
        r1.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(r1, text="Output Format:", width=140, anchor="w").pack(side="left")
        self.fmt_var = ctk.StringVar(value="Excel (.xlsx)")
        ctk.CTkOptionMenu(r1, values=["Excel (.xlsx)", "CSV (.csv) — No Row Limit"], variable=self.fmt_var, width=230).pack(side="left", padx=6)

        r2 = ctk.CTkFrame(opts, fg_color="transparent")
        r2.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(r2, text="Row Mode:", width=140, anchor="w").pack(side="left")
        self.mode_var = ctk.StringVar(value="One row per line")
        ctk.CTkOptionMenu(r2, values=["One row per line", "One row per page"], variable=self.mode_var, width=230).pack(side="left", padx=6)

        r3 = ctk.CTkFrame(opts, fg_color="transparent")
        r3.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(r3, text="Max rows / sheet:", width=140, anchor="w").pack(side="left")
        self.rows_per_sheet = ctk.CTkEntry(r3, width=130)
        self.rows_per_sheet.insert(0, "1000000")
        self.rows_per_sheet.pack(side="left", padx=6)
        ctk.CTkLabel(r3, text="(Auto-creates Data_2, Data_3… Excel limit: 1,048,576)", text_color="gray", font=ctk.CTkFont(size=11)).pack(side="left", padx=6)

        r4 = ctk.CTkFrame(opts, fg_color="transparent")
        r4.pack(fill="x", padx=16, pady=(4, 14))
        ctk.CTkLabel(r4, text="Split file every N rows:", width=140, anchor="w").pack(side="left")
        self.split_rows = ctk.CTkEntry(r4, width=130)
        self.split_rows.insert(0, "0")
        self.split_rows.pack(side="left", padx=6)
        ctk.CTkLabel(r4, text="(0 = single .xlsx workbook with multiple sheets)", text_color="gray", font=ctk.CTkFont(size=11)).pack(side="left", padx=6)

        # Progress card
        prog = ctk.CTkFrame(self, corner_radius=12)
        prog.pack(fill="x", pady=10)
        self.prog_label = ctk.CTkLabel(prog, text="Ready to convert.", font=ctk.CTkFont(size=13))
        self.prog_label.pack(anchor="w", padx=16, pady=(12, 4))
        self.prog_bar = ctk.CTkProgressBar(prog)
        self.prog_bar.set(0)
        self.prog_bar.pack(fill="x", padx=16, pady=(4, 14))

        # Action buttons
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", pady=6)
        self.start_btn = ctk.CTkButton(btns, text="Start Conversion", width=160, command=self._start)
        self.start_btn.pack(side="left", padx=(0, 8))
        self.cancel_btn = ctk.CTkButton(btns, text="Cancel", width=100, fg_color="gray30", state="disabled", command=self._cancel)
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
        self.prog_label.configure(text="Starting streaming conversion...")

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
            self.prog_label.configure(text="Cancelling safely after current page...")

    def _finish(self, res: dict):
        self.start_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        status = "Cancelled" if res.get("cancelled") else "Completed"
        summary = f"{status}: {res['pages_processed']:,} pages → {res['total_rows']:,} rows across {len(res['files_created'])} file(s)."
        self.prog_label.configure(text=summary)
        self.app.set_status(summary)
        messagebox.showinfo("PDF to Excel", summary)

    def _fail(self, exc: Exception):
        self.start_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.prog_label.configure(text=f"Error: {exc}")
        self.app.set_status(f"Error: {exc}")
        messagebox.showerror("PDF to Excel Error", str(exc))
