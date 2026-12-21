from pathlib import Path
from pypdf import PdfReader, PdfWriter


def get_page_count(input_path: str) -> int:
    reader = PdfReader(input_path)
    return len(reader.pages)


def merge_pdfs(input_paths: list[str], output_path: str) -> int:
    writer = PdfWriter()
    total_pages = 0
    for path in input_paths:
        reader = PdfReader(path)
        for page in reader.pages:
            writer.add_page(page)
            total_pages += 1
    with open(output_path, "wb") as f:
        writer.write(f)
    return total_pages


def split_into_individual_pages(input_path: str, output_dir: str) -> int:
    reader = PdfReader(input_path)
    out_folder = Path(output_dir)
    out_folder.mkdir(parents=True, exist_ok=True)
    stem = Path(input_path).stem

    for idx, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        with open(out_folder / f"{stem}_page_{idx + 1}.pdf", "wb") as f:
            writer.write(f)
    return len(reader.pages)


def split_by_range(input_path: str, output_path: str, start_page: int, end_page: int) -> int:
    """1-based inclusive page range."""
    reader = PdfReader(input_path)
    writer = PdfWriter()
    total = len(reader.pages)
    start_idx = max(0, start_page - 1)
    end_idx = min(total, end_page)
    if start_idx >= end_idx:
        raise ValueError(f"Invalid range {start_page}-{end_page} for PDF with {total} page(s).")
    for page in reader.pages[start_idx:end_idx]:
        writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return end_idx - start_idx


def split_into_chunks(input_path: str, output_dir: str, chunk_size: int) -> int:
    if chunk_size < 1:
        raise ValueError("Chunk size must be at least 1.")
    reader = PdfReader(input_path)
    out_folder = Path(output_dir)
    out_folder.mkdir(parents=True, exist_ok=True)
    stem = Path(input_path).stem
    total = len(reader.pages)
    count = 0

    for start in range(0, total, chunk_size):
        writer = PdfWriter()
        end = min(start + chunk_size, total)
        for page in reader.pages[start:end]:
            writer.add_page(page)
        with open(out_folder / f"{stem}_{start + 1}_to_{end}.pdf", "wb") as f:
            writer.write(f)
        count += 1
    return count
