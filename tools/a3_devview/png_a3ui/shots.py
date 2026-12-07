import asyncio, json
from playwright.async_api import async_playwright
URL='file:///mnt/user-data/uploads/cathreport/demo/cath-report-demo.html'
async def discard(pg):
    for x in await pg.query_selector_all('.modal-f button'):
        if (await x.inner_text()).strip()=='取消': await x.click(); await pg.wait_for_timeout(400); return
async def nav(pg,n):
    await pg.click(f'.sidenav .nav-item > button:first-child >> text="{n}"'); await pg.wait_for_timeout(700); await discard(pg)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=ja-JP'])
        ctx=await b.new_context(viewport={'width':1600,'height':900},locale='ja-JP',device_scale_factor=1.5); pg=await ctx.new_page()
        await pg.add_init_script('window.print=()=>{}')
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        await pg.screenshot(path='login.png')
        await (await pg.query_selector_all('.login-demo tr'))[1].click(); await pg.click('.login-btn'); await pg.wait_for_timeout(1500)
        await pg.screenshot(path='list.png')
        rows=await pg.query_selector_all('.list-tbl tbody tr')
        await (await rows[5].query_selector('.open-btn')).click(); await pg.wait_for_timeout(1200)
        R={}
        for n,f in [('患者情報入力','patient'),('カテ記録','cath'),('CAG/LVG','cag'),('Restudy','restudy'),('PCI','pci'),('Pressure/IVUS','piv'),('画像','images'),('PCPS','pcps'),('カンファレンス','conf'),('MACE','mace'),('集計','stats')]:
            await nav(pg,n); await pg.screenshot(path=f'{f}.png')
        # layout regions on cath screen
        await nav(pg,'カテ記録')
        R=await pg.evaluate('''(()=>{const r=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height]};
          return {topbar:r('.topbar'),sidenav:r('.sidenav'),patient:r('.hdr-patient'),history:r('.hdr-history'),tabs:r('.main .tabs'),navstatus:r('.nav-status'),navrec:r('.nav-rec'),navhist:r('.nav-hist-title'),panel:r('section.tone-slate'),save:r('.tb-save'),labs:r('section.labs-panel')}})()''')
        json.dump(R,open('regions.json','w'))
        # dirty + guard
        await pg.fill('[data-path="report.cathRecord.body.height"]','160'); await pg.wait_for_timeout(200)
        await pg.screenshot(path='dirty.png')
        await pg.click('.sidenav .nav-item > button:first-child >> text="CAG/LVG"'); await pg.wait_for_timeout(600)
        await pg.screenshot(path='guard.png')
        for x in await pg.query_selector_all('.modal-f button'):
            if (await x.inner_text()).strip()=='キャンセル': await x.click(); break
        await pg.wait_for_timeout(500); await pg.screenshot(path='changed.png')
        await pg.click('.badge-status'); await pg.wait_for_timeout(600); await pg.screenshot(path='confirm.png')
        for x in await pg.query_selector_all('.modal button'):
            if 'キャンセル' in await x.inner_text(): await x.click(); break
        await pg.click('button:has-text("検査報告書")'); await pg.wait_for_timeout(1200); await pg.screenshot(path='print.png')
        await b.close()
asyncio.run(main())
