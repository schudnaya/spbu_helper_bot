import os
import sqlite3

MAX_FILE_SIZE_MB = 50

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")
FILES_DIR = os.path.join(BASE_DIR, "files")


def get_connection():
    return sqlite3.connect(DB_PATH)


def list_files():
    files = [
        f for f in os.listdir(FILES_DIR)
        if os.path.isfile(os.path.join(FILES_DIR, f))
    ]

    if not files:
        print("❌ В папке files нет файлов.")
        return []

    print("\n📂 Доступные файлы:\n")

    for i, filename in enumerate(files, start=1):
        size_mb = os.path.getsize(os.path.join(FILES_DIR, filename)) / (1024 * 1024)
        print(f"{i}. {filename} ({size_mb:.2f} МБ)")

    return files


def register_file():
    print("=== Регистрация файла ===")

    files = list_files()
    if not files:
        return

    try:
        choice = int(input("\nВведите номер файла: "))
        filename = files[choice - 1]
    except (ValueError, IndexError):
        print("❌ Неверный выбор.")
        return

    file_path = os.path.join(FILES_DIR, filename)
    size_mb = os.path.getsize(file_path) / (1024 * 1024)

    print(f"\nВыбран файл: {filename}")

    category = input("Категория (например: экономика): ").strip()
    material_type = input("Тип (Учебник/Материал): ").strip()
    degree = input("Степень (Бакалавриат/Магистратура): ").strip()
    direction = input("Направление: ").strip()
    semester = input("Семестр: ").strip()
    discipline = input("Дисциплина: ").strip()

    external_url = None
    if size_mb > MAX_FILE_SIZE_MB:
        print(f"⚠ Файл больше {MAX_FILE_SIZE_MB} МБ ({size_mb:.2f} МБ)")
        external_url = input("Введите ссылку для скачивания: ").strip()

    relative_path = os.path.join("files", filename)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO files
        (path, category, material_type, degree, direction, semester, discipline, external_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(path) DO UPDATE SET
            category=excluded.category,
            material_type=excluded.material_type,
            degree=excluded.degree,
            direction=excluded.direction,
            semester=excluded.semester,
            discipline=excluded.discipline,
            external_url=excluded.external_url
    """, (
        relative_path,
        category,
        material_type,
        degree,
        direction,
        semester,
        discipline,
        external_url
    ))

    conn.commit()

    if cursor.rowcount == 1:
        print("\n✅ Файл добавлен или обновлён успешно!")

    conn.close()


if __name__ == "__main__":
    register_file()