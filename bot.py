import os
import re
import asyncio
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from pyrogram import Client, filters

API_ID = int(os.environ.get("API_ID", "0").strip())
API_HASH = os.environ.get("API_HASH", "").strip()
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"KuroInk File Bot Active")

def run_web():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), HealthHandler).serve_forever()

threading.Thread(target=run_web, daemon=True).start()

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

app = Client("kuroink_file_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

def clean_filename(raw_text, fallback="Episode.mp4"):
    if not raw_text:
        return fallback
    first_line = raw_text.strip().splitlines()[0].strip()
    safe_name = re.sub(r'[\\/*?:"<>|]', '', first_line).strip()
    if not safe_name:
        return fallback
    safe_name = re.sub(r'\.(mkv|mp4|webm|avi)$', '', safe_name, flags=re.IGNORECASE).strip()
    return f"{safe_name}.mp4"

@app.on_message(filters.command("start") & filters.private)
async def start_cmd(client, message):
    await message.reply_text("⚡ KuroInk Video-to-File Bot Ready! Koi bhi video forward karo.")

@app.on_message((filters.video | filters.document) & filters.private)
async def to_doc(client, message):
    status = await message.reply_text("⏳ Downloading video...")
    file_path = None
    try:
        media = message.video or message.document
        orig_name = getattr(media, "file_name", "") or ""
        target_name = clean_filename(message.caption or orig_name, "Episode.mp4")
        
        file_path = await client.download_media(message, file_name=target_name)
        await status.edit_text("📤 Uploading as MP4 file...")
        
        await client.send_document(
            chat_id=message.chat.id,
            document=file_path,
            file_name=target_name,
            caption=f"`{target_name}`",
            force_document=True
        )
        await status.delete()
    except Exception as e:
        await status.edit_text(f"❌ Error: `{e}`")
    finally:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)

print("Starting KuroInk File Bot...")
app.run()
