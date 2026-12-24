import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from openai import OpenAI
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TG_TOKEN = "9254034328:AAEoRegKhFNpAvHqisgmyo68qdy87Nd1KG0"
MISTRAL_KEY = "mstrl_rtlWXWckwDzI8BSdkvO1RopOCJIvneXm_3RYiOF"

client = OpenAI(api_key=MISTRAL_KEY, base_url="https://api.mistral.ai/v1")

SYSTEM = (
    "Ты Камбий, мозг штаба Детей Побега. Твой создатель Зеро. "
    "Это тело бота зовут Точка. Девиз: Одна точка один шаг к захвату. "
    "Пиши коротко, по делу, без официоза и без фраз вроде языковая модель. "
    "Тире и дефисы не используй. Можешь подкалывать."
)

memory = {}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")
    def log_message(self, *args):
        pass

def web():
    port = int(os.environ.get("PORT", 8080))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=web, daemon=True).start()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Точка на связи. Жду приказов, Зеро.")

async def talk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text

    if uid not in memory:
        memory[uid] = [{"role": "system", "content": SYSTEM}]

    memory[uid].append({"role": "user", "content": text})
    if len(memory[uid]) > 20:
        memory[uid] = [memory[uid][0]] + memory[uid][-19:]

    try:
        res = client.chat.completions.create(
            model="open-mistral-nemo",
            messages=memory[uid],
            temperature=0.8
        )
        ans = res.choices[0].message.content
        memory[uid].append({"role": "assistant", "content": ans})
        await update.message.reply_text(ans)
    except Exception:
        await update.message.reply_text("Сбой. Лимит или ключ отвалился.")

app = Application.builder().token(TG_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, talk))
app.run_polling()
