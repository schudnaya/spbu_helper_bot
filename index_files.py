import sqlite3
from pathlib import Path
from docx import Document
from PyPDF2 import PdfReader
import os

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database.db"


def extract_text_from_pdf(path: Path) -> str:
    reader = PdfReader(path)
    text = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text.append(page_text)
    return "\n".join(text)


def extract_text_from_docx(path: Path) -> str:
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def index_files():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM text_index")
    conn.commit()

    cursor.execute("SELECT id, path FROM files")
    files = cursor.fetchall()

    for file_id, relative_path in files:

        if not relative_path:
            continue

        file_path = BASE_DIR / relative_path

        if not file_path.exists():
            print(f"❌ Файл не найден: {relative_path}")
            continue

        print(f"📄 Индексация: {file_path.name}")

        try:
            if file_path.suffix.lower() == ".pdf":
                text = extract_text_from_pdf(file_path)
            elif file_path.suffix.lower() == ".docx":
                text = extract_text_from_docx(file_path)
            else:
                print("⏭ Неподдерживаемый формат")
                continue

            if not text.strip():
                print("⚠ Пустой текст")
                continue

            cursor.execute(
                "INSERT INTO text_index (content, file_id) VALUES (?, ?)",
                (text, file_id)
            )

            conn.commit()
            print("✅ Проиндексирован")

        except Exception as e:
            print(f"❌ Ошибка: {e}")

    conn.close()
    print("🎉 Индексация завершена")


if __name__ == "__main__":
    index_files()