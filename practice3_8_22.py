import asyncio
import pandas as pd
from playwright.async_api import async_playwright

async def crawl():
    p = await async_playwright().start()
    browser = await p.chromium.launch(headless=True)
    context = await browser.new_context(storage_state="zhilian_state.json")
    page = await context.new_page()
    await page.goto("https://xiaoyuan.zhaopin.com/")
    titles = page.locator(".position-card__job-name")
    count = await titles.count()
    data = []
    for i in range(count):
        text = await titles.nth(i).inner_text()
        data.append({"title": text.strip()})
    df = pd.DataFrame(data)
    df.to_csv("jobs.csv", index=False, encoding="utf-8-sig")
    await browser.close()
    await p.stop()

asyncio.run(crawl())
