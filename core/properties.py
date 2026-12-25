from pypdf import PdfReader, PdfWriter


def read_metadata(input_path: str) -> dict[str, str]:
    reader = PdfReader(input_path)
    meta = reader.metadata or {}
    return {
        "Title": str(meta.get("/Title", "")),
        "Author": str(meta.get("/Author", "")),
        "Subject": str(meta.get("/Subject", "")),
        "Keywords": str(meta.get("/Keywords", "")),
        "Producer": str(meta.get("/Producer", "")),
        "Pages": str(len(reader.pages)),
    }


def write_metadata(input_path: str, output_path: str, title: str, author: str, subject: str, keywords: str) -> None:
    reader = PdfReader(input_path)
    writer = PdfWriter()
    writer.append_pages_from_reader(reader)
    writer.add_metadata({
        "/Title": title,
        "/Author": author,
        "/Subject": subject,
        "/Keywords": keywords,
    })
    with open(output_path, "wb") as f:
        writer.write(f)
