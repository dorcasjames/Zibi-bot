import re

with open('/root/telebot/bot.py', 'r') as f:
    content = f.read()

old = '''    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=4))
        if not results:
            await update.message.reply_text("No results found.")
            return
        summary_prompt = f"Based on these search results, give a smart concise answer to: \'{query}\'\\n\\nResults:\\n"
        for r in results:
            summary_prompt += f"- {r[\'title\']}: {r[\'body\']}\\n"
        await ask_groq(update, summary_prompt)'''

new = '''    try:
        results = list(gsearch(query, num_results=4, advanced=True))
        if not results:
            await update.message.reply_text("No results found.")
            return
        summary_prompt = f"Based on these search results, give a smart concise answer to: \'{query}\'\\n\\nResults:\\n"
        for r in results:
            summary_prompt += f"- {r.title}: {r.description}\\n"
        await ask_groq(update, summary_prompt)'''

content = content.replace(old, new)
with open('/root/telebot/bot.py', 'w') as f:
    f.write(content)
print("Done")
