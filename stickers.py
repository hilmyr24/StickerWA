from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from pywa_stickers import Sticker
import os
import zipfile

TOKEN = "8249485255:AAEFxkdKgmgjib_UtyxK-RMxBiiEVYt5UDI"

# Simpan preferensi user: { user_id: {"pack": ..., "author": ...} }
user_prefs = {}
# Simpan list stiker user: { user_id: [list path sticker] }
user_stickers = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Halo! Kirim /setpack NamaPack | Author untuk atur pack.\n"
        "Lalu kirim gambar untuk dijadikan stiker WhatsApp!"
    )

async def set_pack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.replace("/setpack", "").strip()
    if "|" not in text:
        await update.message.reply_text("Format salah. Gunakan: /setpack NamaPack | Author")
        return
    pack, author = [t.strip() for t in text.split("|", 1)]
    user_id = update.message.from_user.id
    user_prefs[user_id] = {"pack": pack, "author": author}
    user_stickers[user_id] = []  # reset daftar stiker
    await update.message.reply_text(f"✅ Pack diatur ke *{pack}* oleh *{author}*.", parse_mode="Markdown")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_id not in user_prefs:
        await update.message.reply_text("❌ Kamu belum set pack. Gunakan /setpack dulu.")
        return

    file = await update.message.photo[-1].get_file()
    file_path = f"{user_id}_input.jpg"
    await file.download_to_drive(file_path)

    # ambil preferensi user
    pack = user_prefs[user_id]["pack"]
    author = user_prefs[user_id]["author"]

    # convert jadi stiker WA
    sticker_path = f"{user_id}_sticker_{len(user_stickers[user_id])+1}.webp"
    sticker = Sticker(file_path, pack=pack, author=author)
    sticker.save(sticker_path)

    # simpan stiker ke list user
    user_stickers[user_id].append(sticker_path)

    await update.message.reply_document(open(sticker_path, "rb"), caption="Stiker berhasil dibuat 🎉")

async def export_pack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_id not in user_stickers or not user_stickers[user_id]:
        await update.message.reply_text("❌ Kamu belum punya stiker di pack ini.")
        return

    zip_name = f"{user_prefs[user_id]['pack']}_pack.zip"
    with zipfile.ZipFile(zip_name, "w") as zipf:
        for path in user_stickers[user_id]:
            zipf.write(path, os.path.basename(path))

    await update.message.reply_document(open(zip_name, "rb"), caption="📦 Ini pack WhatsApp kamu!")
