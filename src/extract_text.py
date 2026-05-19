from pathlib import Path

from docx import Document
from pypdf import PdfReader


def extract_text_from_txt(file_path: Path) -> str:
    return file_path.read_text(encoding="utf-8")


def extract_text_from_pdf(file_path: Path) -> str:
    reader = PdfReader(str(file_path))
    pages = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)

    return "\n".join(pages)


def extract_text_from_docx(file_path: Path) -> str:
    document = Document(str(file_path))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]

    return "\n".join(paragraphs)


def extract_text(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    if path.suffix == ".txt":
        return extract_text_from_txt(path)

    if path.suffix == ".pdf":
        return extract_text_from_pdf(path)

    if path.suffix == ".docx":
        return extract_text_from_docx(path)

    raise ValueError("Format non supporté. Utilisez .txt, .pdf ou .docx.")
