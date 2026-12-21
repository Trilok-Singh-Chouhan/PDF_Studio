from pathlib import Path
from pypdf import PdfReader


def extract_text(input_path: str) -> str:
    reader = PdfReader(input_path)
    parts = []
    for idx, page in enumerate(reader.pages, start=1):
        parts.append(f"--- Page {idx} ---\n{page.extract_text() or ''}")
    return "\n\n".join(parts)


def extract_images(input_path: str, output_dir: str) -> int:
    reader = PdfReader(input_path)
    out_folder = Path(output_dir)
    out_folder.mkdir(parents=True, exist_ok=True)
    saved = 0
    for page_idx, page in enumerate(reader.pages, start=1):
        for img_idx, image_file in enumerate(page.images, start=1):
            filename = f"page{page_idx}_img{img_idx}_{image_file.name}"
            with open(out_folder / filename, "wb") as f:
                f.write(image_file.data)
            saved += 1
    return saved


def extract_attachments(input_path: str, output_dir: str) -> int:
    reader = PdfReader(input_path)
    out_folder = Path(output_dir)
    out_folder.mkdir(parents=True, exist_ok=True)
    saved = 0
    for name, data_list in reader.attachments.items():
        for idx, data in enumerate(data_list):
            out_name = name if idx == 0 else f"{idx}_{name}"
            with open(out_folder / out_name, "wb") as f:
                f.write(data)
            saved += 1
    return saved
