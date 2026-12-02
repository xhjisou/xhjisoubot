import os
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from psycopg import AsyncConnection

TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_URL = os.environ["WEBHOOK_URL"]
DATABASE_URL = os.environ["DATABASE_URL"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("极搜 · XH 已上线！把机器人拉进群即可自动收录，私聊发 /search 关键词 搜索。")

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kw = " ".join(context.args)
    if not kw:
        await update.message.reply_text("用法：/search 关键词")
        return
    async with await AsyncConnection.connect(DATABASE_URL) as conn:
        rows = await conn.fetch("SELECT title, link FROM groups WHERE title ILIKE $1 LIMIT 10", f"%{kw}%")
    if not rows:
        await update.message.reply_text(f"没搜到「{kw}」相关群组。")
        return
    text = "\n".join(f"• {r['title']} {r['link'] or ''}" for r in rows)
    await update.message.reply_text(f"搜到以下结果：\n{text}")

async def init_db():
    async with await AsyncConnection.connect(DATABASE_URL) as conn:
        await conn.execute("CREATE TABLE IF NOT EXISTS groups (id BIGINT PRIMARY KEY, title TEXT, link TEXT)")

async def main():
    await init_db()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("search", search))
    await app.bot.set_webhook(WEBHOOK_URL.rstrip("/") + "/webhook")
    await app.run_webhook(listen="0.0.0.0", port=int(os.environ.get("PORT", 10000)), url_path="webhook", webhook_url=WEBHOOK_URL.rstrip("/") + "/webhook")

if __name__ == "__main__":
    asyncio.run(main())
