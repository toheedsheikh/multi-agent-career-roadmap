import PyPDF2

MIN_CHARS = 50


def read_pdf(file_or_path) -> str:
    """Text from an uploaded file object or a path."""
    if isinstance(file_or_path, str):
        with open(file_or_path, "rb") as f:
            return _pages_to_text(PyPDF2.PdfReader(f))
    return _pages_to_text(PyPDF2.PdfReader(file_or_path))


def _pages_to_text(reader) -> str:
    parts = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            parts.append(text)
    return "\n".join(parts).strip()


def check_resume_text(text: str) -> str:
    text = (text or "").strip()
    if len(text) < MIN_CHARS:
        raise ValueError("Not enough readable text in the resume. Scanned PDFs without a text layer will not work.")
    return text
