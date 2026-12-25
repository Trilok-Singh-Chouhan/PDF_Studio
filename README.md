# PDF Studio Pro — Desktop PDF Workbench

![Version](https://img.shields.io/badge/version-2.1.0-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-green)
![UI](https://img.shields.io/badge/UI-CustomTkinter-1f538d)
![License](https://img.shields.io/badge/license-MIT%20%7C%20Apache%202.0%20%7C%20GPLv3-orange)

A modular, open-source desktop PDF utility workbench built with **Python**, **CustomTkinter**, **pypdf**, **openpyxl**, **pypdfium2**, and **Pillow**. Designed with clean separation of concerns between backend engines and UI views, asynchronous background threading, live page previews, and full activity logging.

---

## Key Highlights

* **All-in-One Offline Workbench:** Perform everyday and enterprise-scale PDF operations locally without uploading files to third-party servers.
* **Modern Adaptive UI:** Clean sidebar navigation with **Dark**, **Light**, and **System** theme switching, status bar, and progress indicators.
* **Non-Blocking Performance:** All heavy PDF processing runs in daemon background threads so the interface stays responsive.
* **Live Document Preview:** Automatically renders a thumbnail of page 1 using `pypdfium2` and `Pillow`.
* **Built-In Activity Logging:** Rotating log file (`~/.pdf_studio_pro/app.log`) tracks operations and errors for easy debugging.
* **One-Click Windows Launch:** Includes `Run_PDF_Studio.bat` (auto-installs/verifies dependencies) and a custom multi-size desktop icon (`pdf_studio.ico`).

---

## Features & Modules

### 1. File Management (`core/file_management.py`)
* **Merge PDFs:** Combine multiple PDFs with interactive reorder controls (Move Up / Down / Clear).
* **Split Every Page:** Export every page into its own individual PDF file.
* **Extract Page Range:** Pull a specific inclusive range (e.g., pages 2–5) into a new document.
* **Split into Chunks:** Divide large PDFs into fixed-size chunk files (e.g., 10 pages per file).

### 2. Page Management (`core/page_management.py`)
* **Rotate Pages:** Rotate all pages by 90°, 180°, or 270°.
* **Delete Pages:** Remove specific pages by comma-separated page numbers (e.g., `1, 3, 5`).
* **Crop Margins:** Trim left, bottom, right, and top margins in points (`pt`).
* **Watermark / Stamp Overlay:** Overlay a watermark PDF onto every page of a source document.

### 3. Extract & Export (`core/extract_export.py`)
* **Extract Text:** Pull text from all pages with an in-app preview window and one-click `.txt` export.
* **Extract Images:** Save all embedded images from every page to a chosen folder.
* **Extract Attachments:** Pull embedded file attachments out of PDFs.

### 4. High-Volume PDF to Excel / CSV (`core/pdf_to_excel.py`)
* **Designed for Massive Page Counts:** Handles undefined/huge documents — **50,000**, **100,000 (1 lakh)**, **500,000**, and **1 million+ pages**.
* **Streaming Low-RAM Architecture:** Reads lazily page-by-page with `pypdf` and streams rows straight to disk using `openpyxl(write_only=True)`.
* **Automatic Worksheet Sharding:** Automatically rolls over to `Data_2`, `Data_3`, … before hitting Excel's hard limit of `1,048,576` rows per sheet.
* **Multi-File Splitting & CSV Export:** Optionally split output into multiple `.xlsx` files every *N* rows, or export directly to **`.csv`** with no row limit.
* **Export Modes:** Choose between **One row per line** or **One row per page**.
* **Live Progress & Safe Cancel:** Real-time page/row counters and a thread-safe cancel button.

### 5. Security & Encryption (`core/security.py`)
* **AES-256 Encryption:** Lock PDFs with User and Owner passwords.
* **Decryption:** Unlock password-protected PDFs safely with wrong-password validation.

### 6. Properties & Metadata (`core/properties.py`)
* Inspect and edit embedded PDF document metadata: **Title**, **Author**, **Subject**, and **Keywords**.

### 7. PDF Forms (`core/forms.py`)
* Auto-detect interactive fillable text form fields, edit their values in-app, and save the filled PDF.

### 8. Structure & Bookmarks (`core/structure.py`)
* Inspect hierarchical document bookmarks/outlines and page annotations.
* Add new bookmarks pointing to any specified page.

---

## Project Architecture

```text
PDF_Studio/
├── core/                      # Pure backend engines (no GUI dependencies)
│   ├── __init__.py
│   ├── file_management.py     # Merge, split, chunk, page count
│   ├── page_management.py     # Rotate, delete, crop, watermark
│   ├── extract_export.py      # Text, image, and attachment extraction
│   ├── pdf_to_excel.py        # High-volume streaming PDF -> XLSX/CSV
│   ├── security.py            # AES-256 encrypt / decrypt
│   ├── properties.py          # Metadata read / write
│   ├── forms.py               # Interactive form detection & filling
│   └── structure.py           # Bookmarks / outline & annotations
├── gui/                       # CustomTkinter desktop interface
│   ├── __init__.py
│   ├── app.py                 # Main window, sidebar, theme & task runner
│   ├── components.py          # Reusable FilePickerRow & live PreviewCard
│   └── views/                 # Individual modular tab views
│       ├── __init__.py
│       ├── file_view.py
│       ├── page_view.py
│       ├── extract_view.py
│       ├── excel_view.py
│       ├── security_view.py
│       ├── properties_view.py
│       ├── forms_view.py
│       └── structure_view.py
├── utils/                     # Shared infrastructure
│   ├── __init__.py
│   ├── logger.py              # Rotating file + console logger
│   └── threading_utils.py     # Background worker helper for Tk main loop
├── main.py                    # Application entry point
├── requirements.txt           # Python package dependencies
├── Run_PDF_Studio.bat         # One-click Windows launcher
├── pdf_studio.ico             # Multi-size desktop application icon
├── LICENSE-MIT                # MIT License
├── LICENSE-APACHE             # Apache License 2.0
├── LICENSE-GPL                # GNU General Public License v3.0
└── README.md
