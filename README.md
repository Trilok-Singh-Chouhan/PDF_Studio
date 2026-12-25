# PDF Studio Pro v2.1.0 — Desktop PDF Workbench

A production-grade, modular desktop PDF utility application built with **CustomTkinter** (modern Tkinter), **pypdf**, **openpyxl**, **pypdfium2**, and **Pillow**. Suitable as a **Final Year Engineering / CS Capstone Project**.

## What's New in v2.1.0
- **New Module — PDF to Excel (`core/pdf_to_excel.py` & `gui/views/excel_view.py`)**:
  - Designed for **massive / undefined page counts** (50,000 pages, 1 lakh, 500k, 1 million+ pages).
  - **Streaming Architecture**: Processes PDFs page-by-page in constant memory using `openpyxl(write_only=True)` (never loads all rows into RAM).
  - **Automatic Sheet Sharding**: Automatically rolls over to a new worksheet (`Data_1`, `Data_2`, …) before hitting Excel's hard limit of `1,048,576` rows per sheet.
  - **Optional Multi-File Splitting**: Also supports splitting output across multiple `.xlsx` files (e.g., 500,000 rows per file) or streaming directly to ultra-fast **`.csv`** for huge datasets.
  - **Live Progress Updates**: Reports real-time page/row progress and supports safe cancellation.
- Updated version branding to **v2.1.0**.

## Key Modules (`core/` & `gui/views/`)
1. **File Management** — Merge (with reorder), Split every page, Extract range, Split chunks.
2. **Page Management** — Rotate, Delete specific pages, Crop margins, Watermark/Stamp overlay.
3. **Extract & Export** — Extract text, embedded images, and file attachments.
4. **PDF to Excel (NEW)** — High-volume streaming PDF → `.xlsx` / `.csv` converter.
5. **Security** — AES-256 Encryption & Decryption.
6. **Properties** — View & edit PDF Metadata.
7. **Forms** — Auto-detect & fill interactive PDF form fields.
8. **Structure** — Inspect bookmarks/annotations & add new bookmarks.

## Quick Launch (Windows)
Double-click **`Run_PDF_Studio.bat`** to automatically install/verify dependencies and launch the app.

## Manual Setup & Run
```bash
pip install -r requirements.txt
python main.py
```
