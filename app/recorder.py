import asyncio, os, re, time
from pathlib import Path
from playwright.async_api import async_playwright

PROFILE = os.getenv("PROFILE_DIR", "/data/browser-profile")
OUT = Path(os.getenv("RECORDINGS_DIR", "/data/recordings"))
DISPLAY = os.getenv("DISPLAY", ":99")

def platform_for(url):
    u = url.lower()
    if "zoom.us" in u: return "zoom"
    if "meet.google.com" in u: return "meet"
    raise ValueError("Only Zoom and Google Meet links are supported")

async def record(url, duration_minutes, job_id):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"meeting-{job_id}-{int(time.time())}.mp4"
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            PROFILE, headless=False, viewport={"width": 1280, "height": 720},
            args=["--autoplay-policy=no-user-gesture-required", "--use-fake-ui-for-media-stream"])
        page = await ctx.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(5000)
        for label in ["Join now", "Ask to join", "Join", "Join from your browser", "Continue"]:
            try:
                await page.get_by_role("button", name=re.compile(label, re.I)).first.click(timeout=2500)
                await page.wait_for_timeout(2000)
            except Exception: pass
        seconds = max(60, min(duration_minutes, int(os.getenv("MAX_DURATION_MINUTES", "180"))) * 60)
        cmd = ["ffmpeg", "-y", "-f", "x11grab", "-video_size", os.getenv("VIDEO_SIZE", "1280x720"),
               "-framerate", os.getenv("FPS", "15"), "-i", f"{DISPLAY}.0", "-f", "pulse", "-i", "default",
               "-t", str(seconds), "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
               "-c:a", "aac", str(path)]
        proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        _, err = await proc.communicate()
        await ctx.close()
        if proc.returncode != 0: raise RuntimeError(err.decode(errors="replace")[-1000:])
    return str(path)
