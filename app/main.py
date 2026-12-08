import asyncio, os
from pathlib import Path
from aiogram import Bot, Dispatcher, Router
from aiogram.filters import Command
from aiogram.types import Message
from dotenv import load_dotenv
from . import db
from .drive import upload
from .recorder import platform_for, record

load_dotenv()
bot = Bot(os.environ["TELEGRAM_BOT_TOKEN"])
dp = Dispatcher(); router = Router(); dp.include_router(router)
CHANNEL = os.getenv("TELEGRAM_CHANNEL_ID", "")
allowed = {x.strip() for x in os.getenv("TELEGRAM_ALLOWED_USERS", "").split(",") if x.strip()}

def permitted(m): return not allowed or str(m.from_user.id) in allowed

@router.message(Command("start"))
async def start(m: Message):
    if permitted(m): await m.answer("Send /add MEETING_URL 180. Commands: /list /status /cancel JOB_ID")

@router.message(Command("add"))
async def add(m: Message):
    if not permitted(m): return
    parts = m.text.split()
    if len(parts) < 2: return await m.answer("Usage: /add MEETING_URL 180")
    try:
        platform = platform_for(parts[1]); duration = int(parts[2]) if len(parts) > 2 else 180
        duration = max(1, min(duration, int(os.getenv("MAX_DURATION_MINUTES", "180"))))
        job_id = db.add(parts[1], platform, duration)
        await m.answer(f"Queued job {job_id} ({platform}, {duration} minutes).")
    except Exception as e: await m.answer(f"Could not queue link: {e}")

@router.message(Command("list"))
async def listing(m: Message):
    if not permitted(m): return
    rows = db.list_jobs()
    await m.answer("No jobs yet." if not rows else "\n".join(f"#{r['id']} {r['status']} {r['platform']} {r['duration']}m" for r in rows))

@router.message(Command("status"))
async def status(m: Message):
    if not permitted(m): return
    rows = db.list_jobs(1)
    await m.answer("No jobs yet." if not rows else f"#{rows[0]['id']}: {rows[0]['status']}")

@router.message(Command("cancel"))
async def cancel(m: Message):
    if not permitted(m): return
    parts = m.text.split(); ok = len(parts) > 1 and db.cancel(int(parts[1]))
    await m.answer("Cancelled." if ok else "Only queued jobs can be cancelled.")

async def worker():
    while True:
        job = db.next_job()
        if not job: await asyncio.sleep(5); continue
        try:
            await bot.send_message(CHANNEL, f"Recording job #{job['id']} started as Meeting Recorder.")
            video = await record(job["url"], job["duration"], job["id"])
            link = upload(video, Path(video).name); db.complete(job["id"], link)
            await bot.send_message(CHANNEL, f"Recording #{job['id']} is ready:\n{link}")
            Path(video).unlink(missing_ok=True)
        except Exception as e:
            db.fail(job["id"], str(e)); await bot.send_message(CHANNEL, f"Recording #{job['id']} failed:\n{str(e)[:700]}")

async def main():
    db.init(); asyncio.create_task(worker()); await dp.start_polling(bot)

if __name__ == "__main__": asyncio.run(main())
