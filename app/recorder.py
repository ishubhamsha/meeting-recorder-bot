import asyncio, os, re, signal, time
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
        for selector in [
            'input[placeholder*="name" i]',
            'input[aria-label*="name" i]',
            'input[type="text"]'
        ]:
            try:
                field = page.locator(selector).first
                if await field.is_visible():
                    await field.fill("Meeting Recorder")
                    break
            except Exception:
                pass
        for label in ["Join now", "Ask to join", "Join", "Join from your browser", "Continue"]:
            try:
                button = page.get_by_role("button", name=re.compile(label, re.I)).first
                if not await button.is_visible():
                    button = page.get_by_text(re.compile(label, re.I)).first
                await button.click(timeout=2500)
                await page.wait_for_timeout(2000)
            except Exception: pass
        # A waiting-room request needs admission by the host. Give it a short window,
        # otherwise the job would record the lobby instead of the meeting.
        for _ in range(24):
            body = (await page.locator("body").inner_text()).lower()
            if "ask to join" not in body and "waiting for the host" not in body:
                break
            await page.wait_for_timeout(5000)
        else:
            raise RuntimeError("The recorder is still waiting for the meeting host to admit it.")
        max_minutes = int(os.getenv("MAX_DURATION_MINUTES", "360"))
        seconds = (duration_minutes if duration_minutes > 0 else max_minutes) * 60
        cmd = ["ffmpeg", "-y", "-f", "x11grab", "-video_size", os.getenv("VIDEO_SIZE", "1280x720"),
               "-framerate", os.getenv("FPS", "15"), "-i", f"{DISPLAY}.0", "-f", "pulse", "-i", "default",
               "-t", str(seconds), "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
               "-c:a", "aac", str(path)]
        proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        while proc.returncode is None:
            body = (await page.locator("body").inner_text()).lower()
            ended = any(x in body for x in ["meeting ended", "the meeting has ended", "you left the meeting", "you have been removed"])
            if ended:
                proc.send_signal(signal.SIGINT)
                break
            await page.wait_for_timeout(5000)
        _, err = await proc.communicate()
        await ctx.close()
        if proc.returncode != 0: raise RuntimeError(err.decode(errors="replace")[-1000:])
    return str(path)
