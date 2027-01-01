
from pathlib import Path


SUPPORTED_FORMATS = {".pdf", ".docx", ".txt"}


def load_pdf(file_path):
    """Extract text from a PDF document."""
    import pymupdf

    text_content = []

    with pymupdf.open(file_path) as pdf:
        page_count = len(pdf)

        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text()

            if page_text.strip():
                text_content.append(
                    f"Page {page_number}:\n{page_text}"
                )

    return "\n\n".join(text_content), page_count


def load_docx(file_path):
    """Extract text from a Word document."""
    from docx import Document

    document = Document(file_path)
    text_content = []

    # Extract paragraphs
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text_content.append(paragraph.text)

    # Extract table contents
    for table in document.tables:
        for row in table.rows:
            row_text = " | ".join(
                cell.text.strip() for cell in row.cells
            )
            if row_text.strip():
                text_content.append(row_text)

    return "\n".join(text_content), None


def load_txt(file_path):
    """Extract text from a TXT document."""

    with open(file_path, "r", encoding="utf-8-sig") as file:
        text = file.read()

    return text, None


def load_document(file_path):
    """
    Load a PDF, DOCX, or TXT document.

    Returns document information and extracted text.
    """

    path = Path(file_path)

    # Check whether the file exists
    if not path.exists():
        raise FileNotFoundError(
            f"Document not found: {path}"
        )

    # Check whether the path is a file
    if not path.is_file():
        raise ValueError("The provided path is not a file.")

    # Check supported format
    extension = path.suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format: {extension}. "
            "Use PDF, DOCX, or TXT."
        )

    # Extract document content
    if extension == ".pdf":
        text, page_count = load_pdf(path)

    elif extension == ".docx":
        text, page_count = load_docx(path)

    else:
        text, page_count = load_txt(path)

    # Check whether the document contains text
    if not text.strip():
        raise ValueError(
            "No readable text found in the document. "
            "The document may be empty or scanned."
        )

    return {
        "file_name": path.name,
        "file_type": extension.replace(".", ""),
        "text": text,
        "page_count": page_count,
        "character_count": len(text)
    }
if __name__ == "__main__":

    sample_path = (
        Path(__file__).parent.parent
        / "test_documents"
        / "Sample.txt"
    )

    result = load_document(sample_path)

    print("\nDOCUMENT INFORMATION")
    print("--------------------")

    print("File Name:", result["file_name"])
    print("File Type:", result["file_type"])
    print("Character Count:", result["character_count"])

    print("\nEXTRACTED CONTENT")
    print("--------------------")

    print(result["text"])