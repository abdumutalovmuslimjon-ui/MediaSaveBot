import os
import logging
import tempfile
import subprocess

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
ApplicationBuilder,
CommandHandler,
MessageHandler,
ContextTypes,
filters,
)

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(name)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
await update.message.reply_text(
"👋 Welcome to MediaSaveBot!\n\n"
"Send me a video and I will extract its audio as MP3.\n\n"
"Use /help to see available commands."
)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
await update.message.reply_text(
"📌 MediaSaveBot Help\n\n"
"/start - Start the bot\n"
"/help - Show help\n\n"
"Send a video to extract its audio as MP3."
)

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
message = update.message
await message.reply_text("⏳ Processing your video...")

with tempfile.TemporaryDirectory() as temp_dir:
    video_path = os.path.join(temp_dir, "video.mp4")
    audio_path = os.path.join(temp_dir, "audio.mp3")

    video = message.video or message.document
    file = await context.bot.get_file(video.file_id)
    await file.download_to_drive(video_path)

    result = subprocess.run(
        [
            "ffmpeg", "-i", video_path,
            "-vn", "-q:a", "2", audio_path
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        await message.reply_text(
            "❌ Could not process this video. Please try another one."
        )
        return

    with open(audio_path, "rb") as audio:
        await message.reply_audio(
            audio=audio,
            filename="MediaSaveBot.mp3"
        )
def main():
if not TOKEN:
raise ValueError("TELEGRAM_BOT_TOKEN is missing!")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(
    MessageHandler(filters.VIDEO | filters.Document.VIDEO, handle_video)
)

print("MediaSaveBot is running...")
app.run_polling()
if name == "main":
main()
