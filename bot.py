#GROUP_CHAT_ID = -5012443431
#tgrc-bot-service-account@tgrchallenge.iam.gserviceaccount.com
#GOOGLE_SHEET_NAME = "TGRChallenge"

from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from config import TELEGRAM_TOKEN
import easyocr
import os

# === KONFIGURASI ===
GOOGLE_SHEET_NAME = "TGRChallenge"
CREDENTIALS_FILE = "service_account.json"
GROUP_CHAT_ID = -5012443431  # Ganti dengan chat ID grup Telegram Anda

# === SETUP GOOGLE SHEETS ===
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name(CREDENTIALS_FILE, scope)
client = gspread.authorize(creds)
sheet = client.open(GOOGLE_SHEET_NAME).sheet1

# === SETUP EASYOCR ===
reader = easyocr.Reader(['en', 'id'])  # Bahasa Inggris & Indonesia

# === FUNGSI UNTUK MENANGANI FOTO ===
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    photo = update.message.photo[-1]

    # Download foto
    file = await context.bot.get_file(photo.file_id)
    file_path = f"temp_{photo.file_id}.jpg"
    await file.download_to_drive(file_path)

    # Jalankan OCR
    result = reader.readtext(file_path)
    extracted_text = " ".join([text[1] for text in result]) if result else "Tidak ada teks terdeteksi"

    # Simpan ke Google Sheets
    sheet.append_row([user.username or user.first_name, photo.file_id, extracted_text])

    # Hapus file sementara
    os.remove(file_path)

    # Balas ke user
    await update.message.reply_text("✅ Screenshot diterima! Data Anda sudah dicatat.")

    # Kirim notifikasi ke grup
    await context.bot.send_message(
        chat_id=GROUP_CHAT_ID,
        text=f"🎉 {user.username or user.first_name} baru saja submit screenshot untuk challenge!\n📄 Teks terdeteksi: {extracted_text[:100]}..."
    )

# === SETUP BOT ===
app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

print("Bot berjalan... Kirim screenshot ke bot Telegram Anda.")
app.run_polling()