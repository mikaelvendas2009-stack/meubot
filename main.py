import os
import yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

TOKEN = "9220794740:AAHtYy5-K7pvHQloz0r09xm0ELWI9Th_B04”

MENSAGEM_START = """MAGNATA MUSIC 🎩

Oque quer escutar hoje chefe?

🎵| Título da música ou artista
🔡| Letra da música
🔗| Link do vídeo + música Instagram/tik Tok

Manda algumas dessas informações que eu já te envio ✅"""

def buscar_5(termo):
    opts = {'quiet': True, 'noplaylist': True, 'extract_flat': True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"ytsearch5:{termo}", download=False)
        return info['entries']

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(MENSAGEM_START)

async def receber_texto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text.strip()
    if texto.startswith("http"):
        await update.message.reply_text("🔗 Recebi seu link, chefe...")
        return

    resultados = buscar_5(texto)
    botoes = []
    for i, r in enumerate(resultados):
        titulo = r.get('title', 'Sem título')[:40]
        video_id = r.get('id', '')
        botoes.append([InlineKeyboardButton(f"🎵 {titulo}", callback_data=f"musica:{video_id}")])
        context.user_data[f"musica:{video_id}"] = r.get('url', '')

    await update.message.reply_text(
        "Qual dessas o senhor procura, chefe? 🕺",
        reply_markup=InlineKeyboardMarkup(botoes)
    )

async def clicou(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    video_id = query.data.split(":", 1)[1]
    url = context.user_data.get(f"musica:{video_id}", "")

    await query.message.reply_text("📥 Baixando a música, chefe...")

    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': 'musica_temp.%(ext)s',
        'quiet': True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        arquivo_mp3 = "musica_temp.mp3"
        if os.path.exists(arquivo_mp3):
            with open(arquivo_mp3, "rb") as audio:
                await query.message.reply_audio(audio=audio)
            os.remove(arquivo_mp3)
        else:
            await query.message.reply_text("❌ Erro ao processar o arquivo de áudio.")
    except Exception as e:
        await query.message.reply_text(f"❌ Ocorreu um erro: {e}")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receber_texto))
    app.add_handler(CallbackQueryHandler(clicou))
    app.run_polling()

if __name__ == "__main__":
    main()
