import asyncio
from playwright.async_api import async_playwright
URL='file:///mnt/user-data/uploads/cathreport/demo/cath-report-demo.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=ja-JP'])
        ctx=await b.new_context(viewport={'width':1600,'height':900},locale='ja-JP',device_scale_factor=1.5); pg=await ctx.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        await (await pg.query_selector_all('.login-demo tr'))[0].click(); await pg.click('.login-btn'); await pg.wait_for_timeout(1500)
        rows=await pg.query_selector_all('.list-tbl tbody tr')
        await (await rows[5].query_selector('.open-btn')).click(); await pg.wait_for_timeout(1200)
        await pg.click('.sidenav .nav-item > button:first-child >> text="カテ記録"'); await pg.wait_for_timeout(600)
        await pg.fill('[data-path="report.cathRecord.body.height"]','160'); await pg.fill('[data-path="report.cathRecord.body.weight"]','83')
        await pg.check('[data-path="report.cathRecord.exam.purpose.evt"]') if await pg.query_selector('[data-path="report.cathRecord.exam.purpose.evt"]') else None
        await pg.click('.tb-save'); await pg.wait_for_timeout(1200)
        await pg.click('button:has-text("項目ごとの変更履歴")'); await pg.wait_for_timeout(1200)
        await (await pg.query_selector('.modal')).screenshot(path='m_history.png')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        await pg.click('.topbar button:has-text("監査ログ")'); await pg.wait_for_timeout(1500)
        ex=await pg.query_selector_all('.modal td button, .modal .expand, .modal td:has-text("▶")')
        for e in ex[:1]:
            try: await e.click(); await pg.wait_for_timeout(500)
            except Exception as er: print(er)
        await (await pg.query_selector('.modal')).screenshot(path='m_audit.png')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        await pg.click('.topbar button:has-text("選択値")'); await pg.wait_for_timeout(1500)
        await (await pg.query_selector('.modal')).screenshot(path='m_options.png')
        await b.close()
asyncio.run(main())
