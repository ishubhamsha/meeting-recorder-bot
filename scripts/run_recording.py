import asyncio, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aiogram import Bot
from app.recorder import record
from app.drive import upload

async def main():
    url = os.environ["MEETING_URL"]
    duration = int(os.getenv("DURATION", "180"))
    job_id = os.getenv("JOB_ID", "github")
    bot = Bot(os.environ["TELEGRAM_BOT_TOKEN"])
    channel = os.environ["TELEGRAM_CHANNEL_ID"]
    try:
        await bot.send_message(channel, f"Recording job #{job_id} started as Meeting Recorder.")
        video = await record(url, duration, job_id)
        link = upload(video, Path(video).name)
        await bot.send_message(channel, f"Recording #{job_id} is ready:\n{link}")
        Path(video).unlink(missing_ok=True)
    except Exception as exc:
        await bot.send_message(channel, f"Recording job #{job_id} failed:\n{str(exc)[:700]}")
        raise
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
