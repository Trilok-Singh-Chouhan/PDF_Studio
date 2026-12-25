from pypdf import PdfReader, PdfWriter


def is_encrypted(input_path: str) -> bool:
    return PdfReader(input_path).is_encrypted


def encrypt_pdf(input_path: str, output_path: str, user_password: str, owner_password: str | None = None) -> None:
    if not user_password:
        raise ValueError("Password cannot be empty.")
    reader = PdfReader(input_path)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.encrypt(
        user_password=user_password,
        owner_password=owner_password or user_password,
        algorithm="AES-256",
    )
    with open(output_path, "wb") as f:
        writer.write(f)


def decrypt_pdf(input_path: str, output_path: str, password: str) -> bool:
    reader = PdfReader(input_path)
    if reader.is_encrypted:
        if reader.decrypt(password) == 0:
            return False
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)
    return True
