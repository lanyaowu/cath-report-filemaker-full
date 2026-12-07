import asyncio
from playwright.async_api import async_playwright
URL='file:///mnt/user-data/uploads/cathreport/demo/cath-report-demo.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=ja-JP'])
        ctx=await b.new_context(viewport={'width':1600,'height':900},locale='ja-JP'); pg=await ctx.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        await (await pg.query_selector_all('.login-demo tr'))[1].click(); await pg.click('.login-btn'); await pg.wait_for_timeout(1500)
        rows=await pg.query_selector_all('.list-tbl tbody tr')
        await (await rows[5].query_selector('.open-btn')).click(); await pg.wait_for_timeout(1200)
        await pg.click('.sidenav .nav-item > button:first-child >> text="PCI"'); await pg.wait_for_timeout(600)
        for t,fn in [('病変形態','07_morph'),('Device','08_dev')]:
            await pg.click(f'.tabs .tab >> text={t}'); await pg.wait_for_timeout(600); await pg.screenshot(path=fn+'.png')
        # dirty state + confirm dialog
        await pg.click('.sidenav .nav-item > button:first-child >> text="カテ記録"'); await pg.wait_for_timeout(600)
        inp=await pg.query_selector('input[data-path$="contrast.volume"]')
        await inp.fill('300'); await pg.wait_for_timeout(300)
        await pg.click('.sidenav .nav-item > button:first-child >> text="PCI"'); await pg.wait_for_timeout(600)
        await pg.screenshot(path='09_guard.png')
        btns=await pg.query_selector_all('.modal-f button'); print([await x.inner_text() for x in btns])
        for x in btns:
            if 'キャンセル' in await x.inner_text(): await x.click()
        await pg.wait_for_timeout(500); await pg.screenshot(path='10_changed.png')
        await b.close()
asyncio.run(main())
