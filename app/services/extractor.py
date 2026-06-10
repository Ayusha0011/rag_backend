import fitz  # PyMuPDF
import os

def extract_text(file_path: str, file_name: str) -> str:
    ext = os.path.splitext(file_name)[1].lower()

    if ext == ".pdf":
        return extract_from_pdf(file_path)
    elif ext == ".txt":
        return extract_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def extract_from_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    full_text = ""
    for page in doc:
        full_text += page.get_text()
    doc.close()
    return full_text.strip()


def extract_from_txt(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read().strip()


if __name__ == "__main__":
    text = extract_text(r"D:\VectorDB\rag_backend\app\services\test.txt", "test.txt")
    print(text[:500])
    print("Total characters:", len(text))