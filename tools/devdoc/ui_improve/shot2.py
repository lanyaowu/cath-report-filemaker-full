import asyncio
from playwright.async_api import async_playwright
URL='file:///mnt/user-data/uploads/cathreport/demo/cath-report-demo.html'
async def nav(pg,name):
    await pg.click(f'.sidenav .nav-item > button:first-child >> text="{name}"'); await pg.wait_for_timeout(700)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=ja-JP'])
        ctx=await b.new_context(viewport={'width':1600,'height':900},locale='ja-JP',timezone_id='Asia/Tokyo'); pg=await ctx.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        await (await pg.query_selector_all('.login-demo tr'))[1].click(); await pg.click('.login-btn'); await pg.wait_for_timeout(1500)
        rows=await pg.query_selector_all('.list-tbl tbody tr')
        await (await rows[5].query_selector('.open-btn')).click(); await pg.wait_for_timeout(1200)
        for n,fn in [('カテ記録','02_cath'),('CAG/LVG','03_cag'),('PCI','04_pci'),('Pressure/IVUS','05_pw'),('患者情報入力','06_pt')]:
            await nav(pg,n); await pg.screenshot(path=fn+'.png')
        # PCI lesion tabs
        await nav(pg,'PCI')
        tabs=await pg.query_selector_all('.tabs .tab'); print([await t.inner_text() for t in tabs])
        await b.close()
asyncio.run(main())
