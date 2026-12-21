# PDF Studio Pro — Desktop PDF Workbench

A modular, production-grade desktop PDF utility application built with **Python**, **CustomTkinter** (modern Tkinter), **pypdf**, **openpyxl**, **pypdfium2**, and **Pillow**. Designed with clean separation of concerns, asynchronous background threading, live page previews, and full audit logging.

---

## Features

- **Modern Dark / Light / System UI** with sidebar navigation, status bar, and progress indicator.
- **Asynchronous Execution**: Heavy PDF operations run in background threads so the GUI never freezes.
- **Live Page Preview**: Renders page 1 thumbnails of any selected PDF using `pypdfium2`.
- **One-Click Windows Launcher**: Includes `Run_PDF_Studio.bat` and a custom multi-size `pdf_studio.ico` icon.

### Core Modules
1. **File Management** — Merge (with reorder up/down), Split every page, Extract page range, Split into chunks.
2. **Page Management** — Rotate, Delete specific pages, Crop margins (in points), Watermark/Stamp overlay.
3. **Extract & Export** — Extract text (preview & save `.txt`), Extract embedded images, Extract attachments.
4. **(will be)PDF to Excel (v2.1.0)** — High-volume streaming PDF to `.xlsx` / `.csv` converter built for massive page counts (50k, 100k, 500k, 1M+ pages) with low RAM usage and automatic sheet sharding.
5. **Security** — AES-256 Encryption (User/Owner passwords) & Decryption.
6. **Properties** — View & edit PDF Metadata (`Title`, `Author`, `Subject`, `Keywords`).
7. **Forms** — Auto-detect & fill interactive PDF text form fields.
8. **Structure** — Inspect bookmarks/outlines & annotations, and add new bookmarks.

---

## Quick Start

### Option 1: Windows One-Click Launcher
Double-click **`Run_PDF_Studio.bat`** inside the `pdf_studio_pro/` folder. It automatically installs/verifies dependencies and launches the application.

### Option 2: Manual Setup
```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
pip install -r requirements.txt
python main.py
```

---

## License

This project is multi-licensed under your choice of:

- [MIT License](LICENSE-MIT)
- [Apache License, Version 2.0](LICENSE-APACHE)
- [GNU General Public License v3.0](LICENSE-GPL)

You may use, modify, and distribute this project under the terms of whichever license best suits your needs.
