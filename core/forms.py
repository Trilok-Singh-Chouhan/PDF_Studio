from pypdf import PdfReader, PdfWriter


def get_form_fields(input_path: str) -> dict[str, str]:
    reader = PdfReader(input_path)
    fields = reader.get_form_text_fields() or {}
    return {k: str(v or "") for k, v in fields.items()}


def fill_form_fields(input_path: str, output_path: str, field_values: dict[str, str]) -> None:
    reader = PdfReader(input_path)
    writer = PdfWriter()
    writer.clone_document_from_reader(reader)
    for page in writer.pages:
        writer.update_page_form_field_values(page, field_values)
    with open(output_path, "wb") as f:
        writer.write(f)
