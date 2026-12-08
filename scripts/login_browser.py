import asyncio, os
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(os.getenv("PROFILE_DIR", "/data/browser-profile"), headless=False)
        page = await ctx.new_page(); await page.goto("https://meet.google.com", wait_until="domcontentloaded")
        print("Log in to the recorder account, then press Enter here.")
        await asyncio.to_thread(input); await ctx.close()

asyncio.run(main())
