from pypdf import PdfReader, PdfWriter


def rotate_pages(input_path: str, output_path: str, angle: int, page_indices: list[int] | None = None) -> int:
    reader = PdfReader(input_path)
    writer = PdfWriter()
    for idx, page in enumerate(reader.pages):
        if page_indices is None or idx in page_indices:
            page.rotate(angle)
        writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return len(reader.pages)


def delete_pages(input_path: str, output_path: str, pages_to_delete_1based: list[int]) -> int:
    reader = PdfReader(input_path)
    writer = PdfWriter()
    drop_set = {p - 1 for p in pages_to_delete_1based}
    kept = 0
    for idx, page in enumerate(reader.pages):
        if idx not in drop_set:
            writer.add_page(page)
            kept += 1
    if kept == 0:
        raise ValueError("Cannot delete all pages from the PDF.")
    with open(output_path, "wb") as f:
        writer.write(f)
    return kept


def crop_pages(input_path: str, output_path: str, left: float, bottom: float, right: float, top: float) -> int:
    reader = PdfReader(input_path)
    writer = PdfWriter()
    for page in reader.pages:
        mb = page.mediabox
        page.cropbox.lower_left = (float(mb.left) + left, float(mb.bottom) + bottom)
        page.cropbox.upper_right = (float(mb.right) - right, float(mb.top) - top)
        writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return len(reader.pages)


def apply_watermark(input_path: str, watermark_path: str, output_path: str) -> int:
    reader = PdfReader(input_path)
    watermark_page = PdfReader(watermark_path).pages[0]
    writer = PdfWriter()
    for page in reader.pages:
        page.merge_page(watermark_page)
        writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return len(reader.pages)
