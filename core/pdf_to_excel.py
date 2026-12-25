"""
Streaming PDF-to-Excel / CSV converter designed for undefined/massive page counts
(50k, 100k, 500k, 1M+ pages).

Key engineering choices:
- Iterates page-by-page using pypdf (constant memory footprint).
- Uses openpyxl(write_only=True) so rows are streamed to disk without filling RAM.
- Automatically shards rows across multiple worksheets (or multiple .xlsx files)
  before reaching Excel's hard limit of 1,048,576 rows per worksheet.
- Supports a progress callback and thread-safe cancellation event.
"""

import csv
import threading
from pathlib import Path
from typing import Callable

from pypdf import PdfReader
from openpyxl import Workbook

EXCEL_MAX_ROWS = 1_048_576
DEFAULT_ROWS_PER_SHEET = 1_000_000  # Safe margin below Excel's 1,048,576 limit


def _iter_pdf_rows(input_path: str, mode: str, cancel_event: threading.Event | None = None):
    """Yields (page_number, row_values) lazily without buffering the entire PDF."""
    reader = PdfReader(input_path)
    total_pages = len(reader.pages)

    for page_num in range(1, total_pages + 1):
        if cancel_event and cancel_event.is_set():
            break
        page = reader.pages[page_num - 1]
        text = page.extract_text() or ""

        if mode == "one_row_per_page":
            cleaned = " ".join(text.splitlines()).strip()
            yield page_num, total_pages, [page_num, cleaned]
        else:
            # Default: one row per non-empty line
            lines = text.splitlines()
            if not lines:
                yield page_num, total_pages, [page_num, 1, ""]
            else:
                for line_idx, line in enumerate(lines, start=1):
                    yield page_num, total_pages, [page_num, line_idx, line]


def convert_pdf_to_excel(
    input_path: str,
    output_path: str,
    mode: str = "one_row_per_line",
    rows_per_sheet: int = DEFAULT_ROWS_PER_SHEET,
    split_files_by_rows: int = 0,
    progress_callback: Callable[[int, int, int, int], None] | None = None,
    cancel_event: threading.Event | None = None,
) -> dict:
    """
    Streams a PDF directly into .xlsx (write_only mode) with automatic sheet sharding
    and optional multi-file splitting.

    Args:
        input_path: Path to source PDF.
        output_path: Base output .xlsx path.
        mode: "one_row_per_line" or "one_row_per_page".
        rows_per_sheet: Max data rows per worksheet (capped safely at EXCEL_MAX_ROWS - 1).
        split_files_by_rows: If > 0, rotates to a new .xlsx file every N rows.
        progress_callback: Called as (page_num, total_pages, total_rows, file_index).
        cancel_event: threading.Event to stop gracefully.
    """
    max_sheet_rows = max(1, min(rows_per_sheet, EXCEL_MAX_ROWS - 1))
    headers = ["Page", "Text"] if mode == "one_row_per_page" else ["Page", "Line", "Text"]

    base = Path(output_path)
    out_dir = base.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = base.stem
    suffix = base.suffix or ".xlsx"

    file_idx = 1
    sheet_idx = 1
    rows_in_sheet = 0
    rows_in_file = 0
    total_rows = 0
    last_page = 0
    created_files: list[str] = []

    def _new_workbook():
        nonlocal wb, ws, sheet_idx, rows_in_sheet, rows_in_file
        wb = Workbook(write_only=True)
        sheet_idx = 1
        ws = wb.create_sheet(title=f"Data_{sheet_idx}")
        ws.append(headers)
        rows_in_sheet = 0
        rows_in_file = 0

    def _save_workbook():
        nonlocal file_idx
        if split_files_by_rows > 0:
            target = out_dir / f"{stem}_part{file_idx}{suffix}"
        else:
            target = out_dir / f"{stem}{suffix}"
        wb.save(str(target))
        created_files.append(str(target))
        file_idx += 1

    wb = None
    ws = None
    _new_workbook()

    for page_num, total_pages, row_vals in _iter_pdf_rows(input_path, mode, cancel_event):
        if split_files_by_rows > 0 and rows_in_file >= split_files_by_rows:
            _save_workbook()
            _new_workbook()
        elif rows_in_sheet >= max_sheet_rows:
            sheet_idx += 1
            ws = wb.create_sheet(title=f"Data_{sheet_idx}")
            ws.append(headers)
            rows_in_sheet = 0

        ws.append(row_vals)
        rows_in_sheet += 1
        rows_in_file += 1
        total_rows += 1
        last_page = page_num

        if progress_callback and (total_rows % 500 == 0 or page_num == total_pages):
            progress_callback(page_num, total_pages, total_rows, file_idx)

    _save_workbook()
    return {
        "pages_processed": last_page,
        "total_rows": total_rows,
        "sheets_in_last_file": sheet_idx,
        "files_created": created_files,
        "cancelled": bool(cancel_event and cancel_event.is_set()),
    }


def convert_pdf_to_csv(
    input_path: str,
    output_path: str,
    mode: str = "one_row_per_line",
    progress_callback: Callable[[int, int, int, int], None] | None = None,
    cancel_event: threading.Event | None = None,
) -> dict:
    """Ultra-fast streaming PDF-to-CSV export with no row limit."""
    headers = ["Page", "Text"] if mode == "one_row_per_page" else ["Page", "Line", "Text"]
    total_rows = 0
    last_page = 0

    with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for page_num, total_pages, row_vals in _iter_pdf_rows(input_path, mode, cancel_event):
            writer.writerow(row_vals)
            total_rows += 1
            last_page = page_num
            if progress_callback and (total_rows % 1000 == 0 or page_num == total_pages):
                progress_callback(page_num, total_pages, total_rows, 1)

    return {
        "pages_processed": last_page,
        "total_rows": total_rows,
        "files_created": [output_path],
        "cancelled": bool(cancel_event and cancel_event.is_set()),
    }
