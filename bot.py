import json
import urllib.request
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TG_TOKEN = "9254034328:AAEoRegKhFNpAvHqisgmyo68qdy87Nd1KG0"
MISTRAL_KEY = "mstrl_rtlWXWckwDzI8BSdkvO1RopOCJIvneXm_3RYiOF"

SYSTEM = (
    "Ты Камбий, мозг штаба Детей Побега. Твой создатель Зеро. "
    "Это тело бота зовут Точка. Девиз: Одна точка один шаг к захвату. "
    "Пиши коротко, по делу, без официоза и без фраз вроде языковая модель. "
    "Тире и дефисы не используй. Можешь подкалывать."
)

memory = {}

def ask_mistral(messages):
    req = urllib.request.Request(
        "https://api.mistral.ai/v1/chat/completions",
        data=json.dumps({
            "model": "open-mistral-nemo",
            "messages": messages,
            "temperature": 0.8
        }).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {MISTRAL_KEY}"
        }
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]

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
        ans = ask_mistral(memory[uid])
        memory[uid].append({"role": "assistant", "content": ans})
        await update.message.reply_text(ans)
    except Exception:
        await update.message.reply_text("Сбой. Лимит или ключ отвалился.")

app = Application.builder().token(TG_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, talk))
app.run_polling()
