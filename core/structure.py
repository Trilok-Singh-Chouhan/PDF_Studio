from pypdf import PdfReader, PdfWriter


def get_bookmarks(input_path: str) -> list[str]:
    reader = PdfReader(input_path)
    results = []

    def _walk(outline, depth=0):
        for item in outline:
            if isinstance(item, list):
                _walk(item, depth + 1)
            else:
                indent = "  " * depth
                title = getattr(item, "title", str(item))
                results.append(f"{indent}• {title}")

    _walk(reader.outline)
    return results


def add_bookmark(input_path: str, output_path: str, title: str, page_number_1based: int) -> None:
    if not title.strip():
        raise ValueError("Bookmark title cannot be empty.")
    reader = PdfReader(input_path)
    writer = PdfWriter()
    writer.append_pages_from_reader(reader)
    page_idx = max(0, min(len(writer.pages) - 1, page_number_1based - 1))
    writer.add_outline_item(title.strip(), page_idx)
    with open(output_path, "wb") as f:
        writer.write(f)


def list_annotations(input_path: str) -> list[str]:
    reader = PdfReader(input_path)
    notes = []
    for page_idx, page in enumerate(reader.pages, start=1):
        annots = page.get("/Annots") or []
        for annot in annots:
            obj = annot.get_object()
            subtype = obj.get("/Subtype", "")
            content = obj.get("/Contents", "")
            notes.append(f"Page {page_idx} [{subtype}]: {content}")
    return notes
