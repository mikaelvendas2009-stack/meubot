import threading, os
from flask import Flask
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot online!"
def run_web():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))
threading.Thread(target=run_web, daemon=True).start()
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import yt_dlp

TOKEN = "9220794740:AAEPHmJtZ8IKXwzeyNjU2DsMdWeqKnmQERs"

ydl_opts = {'format': 'bestaudio/best','outtmpl': '%(title)s.%(ext)s','postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}],'default_search': 'ytsearch5','quiet': True,'noplaylist': True}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Manda o nome da música 🎵")

async def buscar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text
    await update.message.reply_text("Procurando... 🔎")
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(texto, download=False)
        resultados = info.get('entries', [])
    botoes = [[InlineKeyboardButton(f"{r.get('title')}", callback_data=f"dl_{i}")] for i, r in enumerate(resultados[:5])]
    context.user_data['resultados'] = resultados
    await update.message.reply_text("Escolhe uma:", reply_markup=InlineKeyboardMarkup(botoes))

async def baixar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    idx = int(query.data.split("_")[1])
    video = context.user_data['resultados'][idx]
    await query.message.reply_text(f"Baixando: {video['title']}... ⏳")
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(video['webpage_url'], download=True)
        arquivo = ydl.prepare_filename(info).rsplit(".", 1)[0] + ".mp3"
    with open(arquivo, 'rb') as f:
        await query.message.reply_audio(audio=f, title=info.get('title'))
    os.remove(arquivo)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, buscar))
app.add_handler(CallbackQueryHandler(baixar))
print("BOT LIGADO!")
app.run_polling()
