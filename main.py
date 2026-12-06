import threading, os
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import yt_dlp

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot online!"
def run_web():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))
threading.Thread(target=run_web, daemon=True).start()

TOKEN =  "9220794740:AAHtYy5-K7pvHQloz0r09xm0ELWI9Th_B04"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ola! Me manda /buscar nome da musica que eu baixo e te mando o MP3")

async def buscar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Exemplo: /buscar mc kevin")
        return
    termo = " ".join(context.args)
    await update.message.reply_text(f"Baixando {termo}... aguarde")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'musica.%(ext)s',
        'quiet': True,
        'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{termo}", download=True)
            titulo = info.get('entries', [info])[0].get('title', termo)
        with open("musica.mp3", "rb") as audio:
            await update.message.reply_audio(audio=audio, title=titulo, caption=titulo)
        os.remove("musica.mp3")
    except Exception as e:
        await update.message.reply_text(f"Deu erro ao baixar: {e}")

if __name__ == '__main__':
    app_telegram = ApplicationBuilder().token(TOKEN).build()
    app_telegram.add_handler(CommandHandler("start", start))
    app_telegram.add_handler(CommandHandler("buscar", buscar))
    app_telegram.run_polling()
