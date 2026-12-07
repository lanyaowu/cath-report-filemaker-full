import asyncio
from playwright.async_api import async_playwright
URL='http://localhost:8080/'
async def ctx(b, user):
    c = await b.new_context(viewport={'width':1600,'height':900}, locale='ja-JP')
    await c.add_init_script("localStorage.setItem('cath.storageSettings', JSON.stringify({kind:'remote', remoteUrl:'http://localhost:8080/api'}))")
    pg = await c.new_page()
    await pg.goto(URL); await pg.wait_for_selector('#login-user')
    await pg.fill('#login-user', user); await pg.fill('#login-pass', 'x'); await pg.click('.login-btn')
    await pg.wait_for_timeout(1200)
    return pg
