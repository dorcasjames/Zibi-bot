import logging
import httpx
import os
from googlesearch import search as gsearch
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

conversation_history = {}

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conversation_history[user_id] = []
    await update.message.reply_text(
        "👋 Hey Zibiah! I'm your personal AI assistant.\n\n"
        "*Commands:*\n"
        "/start — restart\n"
        "/clear — clear memory\n"
        "/translate [text] — translate text\n"
        "/summarize [text] — summarize text\n"
        "/cybersec [question] — cybersecurity help\n"
        "/search [query] — web search",
        parse_mode="Markdown"
    )

async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conversation_history[user_id] = []
    await update.message.reply_text("🧹 Memory cleared.")

async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = " ".join(context.args)
    if not text:
        await update.message.reply_text("Usage: /translate [your text]")
        return
    await ask_groq(update, f"Translate this to English: {text}")

async def summarize(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = " ".join(context.args)
    if not text:
        await update.message.reply_text("Usage: /summarize [your text]")
        return
    await ask_groq(update, f"Summarize this concisely: {text}")

async def cybersec(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = " ".join(context.args)
    if not text:
        await update.message.reply_text("Usage: /cybersec [your question]")
        return
    await ask_groq(update, f"You are a cybersecurity expert. Answer this: {text}")

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args)
    if not query:
        await update.message.reply_text("Usage: /search [your query]")
        return
    await update.message.reply_text(f"🔍 Searching: {query}...")
    try:
        results = list(gsearch(query, num_results=4, advanced=True))
        if not results:
            await update.message.reply_text("No results found.")
            return
        summary_prompt = f"Based on these search results, give a smart concise answer to: '{query}'\n\nResults:\n"
        for r in results:
            summary_prompt += f"- {r.title}: {r.description}\n"
        await ask_groq(update, summary_prompt)
    except Exception as e:
        await update.message.reply_text(f"❌ Search error: {str(e)}")

async def ask_groq(update: Update, prompt: str):
    user_id = update.effective_user.id
    if user_id not in conversation_history:
        conversation_history[user_id] = []
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [
                        {"role": "system", "content": "You are Zibiah's personal AI assistant. Be smart, concise, and helpful."},
                        *conversation_history[user_id],
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 1024
                },
                timeout=30
            )
            data = response.json()
            reply = data["choices"][0]["message"]["content"]
            conversation_history[user_id].append({"role": "user", "content": prompt})
            conversation_history[user_id].append({"role": "assistant", "content": reply})
            if len(conversation_history[user_id]) > 20:
                conversation_history[user_id] = conversation_history[user_id][-20:]
        await update.message.reply_text(reply)
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")
        print("ERROR:", e)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_groq(update, update.message.text)

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("clear", clear))
app.add_handler(CommandHandler("translate", translate))
app.add_handler(CommandHandler("summarize", summarize))
app.add_handler(CommandHandler("cybersec", cybersec))
app.add_handler(CommandHandler("search", search))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("✅ AI Bot is running...")
app.run_polling()
