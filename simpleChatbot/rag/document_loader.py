import json
from pathlib import Path

from docx import Document
from pypdf import PdfReader


def load_txt(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def load_pdf(path):
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def load_docx(path):
    doc = Document(str(path))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return json.dumps(data, ensure_ascii=False, indent=2)


def load_document(path):
    path = Path(path)
    ext = path.suffix.lower()
    if ext in {".txt", ".md"}:
        return load_txt(path)
    if ext == ".pdf":
        return load_pdf(path)
    if ext == ".docx":
        return load_docx(path)
    if ext == ".json":
        return load_json(path)
    raise ValueError(f"Unsupported file type: {ext}")


def load_all_documents(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    documents = []
    for path in sorted(folder.iterdir()):
        if not path.is_file() or path.suffix.lower() not in {
            ".txt", ".md", ".pdf", ".docx", ".json"
        }:
            continue
        try:
            content = load_document(path)
            if content.strip():
                documents.append({"text": content, "source": path.name})
        except Exception as exc:
            print(f"Could not read {path.name}: {exc}")
    return documents
