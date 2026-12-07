import asyncio
from playwright.async_api import async_playwright
URL='file:///mnt/user-data/uploads/cathreport/demo/cath-report-demo.html'
async def discard(pg):
    for x in await pg.query_selector_all('.modal-f button'):
        if (await x.inner_text()).strip()=='取消': await x.click(); await pg.wait_for_timeout(400); return
async def nav(pg,n):
    await pg.click(f'.sidenav .nav-item > button:first-child >> text="{n}"'); await pg.wait_for_timeout(700); await discard(pg)
async def tab(pg,i):
    await pg.evaluate(f'document.querySelectorAll(".tabs")[0].querySelectorAll(".tab")[{i}].click()'); await pg.wait_for_timeout(600)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=ja-JP'])
        ctx=await b.new_context(viewport={'width':1600,'height':900},locale='ja-JP',device_scale_factor=1.5); pg=await ctx.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        rows=await pg.query_selector_all('.login-demo tr'); print([ (await r.inner_text()).replace('\t',' ') for r in rows])
        await rows[0].click(); await pg.click('.login-btn'); await pg.wait_for_timeout(1500)
        rows=await pg.query_selector_all('.list-tbl tbody tr')
        await (await rows[5].query_selector('.open-btn')).click(); await pg.wait_for_timeout(1200)
        await nav(pg,'カテ記録')
        await pg.fill('[data-path="report.cathRecord.body.height"]','160'); await pg.fill('[data-path="report.cathRecord.body.weight"]','83')
        await pg.click('.tb-save'); await pg.wait_for_timeout(1200)
        await pg.click('button:has-text("項目ごとの変更履歴")'); await pg.wait_for_timeout(1200)
        await pg.screenshot(path='history.png')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        await pg.click('.topbar button:has-text("監査ログ")'); await pg.wait_for_timeout(1500)
        await pg.screenshot(path='audit.png')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        await pg.click('.topbar button:has-text("選択値")'); await pg.wait_for_timeout(1500)
        await pg.screenshot(path='options.png')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        await discard(pg)
        # repeat
        await nav(pg,'Pressure/IVUS'); await tab(pg,0); await pg.screenshot(path='rep_piv.png')
        await nav(pg,'PCI'); await tab(pg,2); await pg.screenshot(path='rep_device.png')
        await tab(pg,0); await pg.screenshot(path='rep_basic.png')
        await nav(pg,'MACE'); await pg.screenshot(path='rep_mace.png')
        dels=await pg.query_selector_all('.rep-del, .rep-del-text')
        print('dels',len(dels))
        await nav(pg,'PCI'); await tab(pg,0)
        d=await pg.query_selector_all('.rep-del')
        if d: await d[0].click(); await pg.wait_for_timeout(600); await pg.screenshot(path='rep_delconfirm.png')
        await b.close()
asyncio.run(main())
