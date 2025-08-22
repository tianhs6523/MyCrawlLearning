import asyncio
from playwright.async_api import async_playwright

async def login_and_save():
    p = await async_playwright().start()
    # 有头模式，方便你自己操作
    browser = await p.chromium.launch(headless=False, slow_mo=50)
    context = await browser.new_context()
    page = await context.new_page()
    await page.goto("https://landing.zhaopin.com/register?identity=c&utm_source=bingsem_b&utm_content=jp&utm_medium=ocpc&utm_campaign=youju02&utm_term=20243016&account_id=2&msclkid=844f4054d44618fe0b9c28fcda336cfe")

    print("👉 请在弹出的浏览器里完成手机号 + 验证码登录，登录后回到控制台按回车...")
    input("按回车继续保存登录状态...")

    # 保存当前的 cookies + localStorage
    await context.storage_state(path="zhilian_state.json")
    print("✅ 登录状态已保存到 zhilian_state.json")

    await browser.close()
    await p.stop()

asyncio.run(login_and_save())
