import os
import sqlite3
from datetime import datetime
from dotenv import load_dotenv

from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

from search import search_files

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

DB_PATH = "database.db"
MAX_FILE_SIZE = 50 * 1024 * 1024

PASSWORD, CHOOSE_MODE, CHOOSE_DIRECTION, ASK_QUERY = range(4)


def get_connection():
    return sqlite3.connect(DB_PATH)


def get_current_month():
    return datetime.now().strftime("%Y-%m")


def user_has_access(telegram_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT access_month FROM users WHERE telegram_id = ?", (telegram_id,))
    row = cursor.fetchone()
    conn.close()
    return row and row[0] == get_current_month()


def check_password(password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM monthly_passwords WHERE month = ?", (get_current_month(),))
    row = cursor.fetchone()
    conn.close()
    return row and row[0] == password


def grant_access(telegram_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (telegram_id, access_month)
        VALUES (?, ?)
        ON CONFLICT(telegram_id)
        DO UPDATE SET access_month=excluded.access_month
    """, (telegram_id, get_current_month()))
    conn.commit()
    conn.close()


MAIN_MENU = ReplyKeyboardMarkup(
    [["Задать вопрос"]],
    resize_keyboard=True
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id

    if user_has_access(telegram_id):
        await update.message.reply_text("Добро пожаловать 👋", reply_markup=MAIN_MENU)
        return ASK_QUERY

    await update.message.reply_text("🔒 Введите пароль:")
    return PASSWORD


async def password_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id

    if check_password(update.message.text.strip()):
        grant_access(telegram_id)
        await update.message.reply_text("✅ Доступ открыт", reply_markup=MAIN_MENU)
        return ASK_QUERY

    await update.message.reply_text("❌ Неверный пароль")
    return PASSWORD


async def handle_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    query = update.message.text.strip()

    results = search_files(query, telegram_id)

    if not results:
        await update.message.reply_text("Ничего не найдено.")
        return ASK_QUERY

    file_id, name, path, external_url = results[0]

    if os.path.exists(path):
        size = os.path.getsize(path)

        if size <= MAX_FILE_SIZE:
            await update.message.reply_document(open(path, "rb"))
        else:
            await update.message.reply_text(
                f"📎 Файл большой.\nСкачать: {external_url}"
            )
    else:
        await update.message.reply_text("Файл недоступен.")

    return ASK_QUERY


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, password_handler)],
            ASK_QUERY: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_query)],
        },
        fallbacks=[]
    )

    app.add_handler(conv)
    app.run_polling()


if __name__ == "__main__":
    main()