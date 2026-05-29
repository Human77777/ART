from io import BytesIO

import fitz
from docx import Document
from fastapi import HTTPException, UploadFile

from app.resume_evidence import latex_to_plain_text


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".tex"}


async def extract_text_from_upload(file: UploadFile) -> str:
    file_name = file.filename or ""
    suffix = _get_suffix(file_name)
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Please upload a PDF, DOCX, TXT, or TEX file.",
        )

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded resume is empty.")

    if suffix == ".pdf":
        text = extract_text_from_pdf_bytes(data)
    elif suffix == ".docx":
        text = extract_text_from_docx_bytes(data)
    elif suffix == ".tex":
        text = latex_to_plain_text(data.decode("utf-8", errors="ignore"))
    else:
        text = data.decode("utf-8", errors="ignore")

    normalized = normalize_text(text)
    if not normalized:
        raise HTTPException(status_code=400, detail="No readable text found in resume.")
    return normalized


def extract_text_from_pdf_bytes(data: bytes) -> str:
    try:
        with fitz.open(stream=data, filetype="pdf") as document:
            return "\n".join(page.get_text() for page in document)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Could not parse PDF resume.") from exc


def extract_text_from_docx_bytes(data: bytes) -> str:
    try:
        document = Document(BytesIO(data))
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Could not parse DOCX resume.") from exc

    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    table_cells: list[str] = []
    for table in document.tables:
        for row in table.rows:
            table_cells.extend(cell.text for cell in row.cells)

    return "\n".join(paragraphs + table_cells)


def normalize_text(text: str) -> str:
    lines = [" ".join(line.split()) for line in text.splitlines()]
    return "\n".join(line for line in lines if line).strip()


def _get_suffix(file_name: str) -> str:
    lower = file_name.lower()
    for suffix in SUPPORTED_EXTENSIONS:
        if lower.endswith(suffix):
            return suffix
    return ""
