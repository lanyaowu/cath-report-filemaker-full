import asyncio, json
from playwright.async_api import async_playwright
URL='file:///mnt/user-data/uploads/cathreport/demo/cath-report-demo.html'
async def nav(pg,n):
    await pg.click(f'.sidenav .nav-item > button:first-child >> text="{n}"'); await pg.wait_for_timeout(600)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':1600,'height':700}); pg=await ctx.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        await (await pg.query_selector_all('.login-demo tr'))[1].click(); await pg.click('.login-btn'); await pg.wait_for_timeout(1500)
        rows=await pg.query_selector_all('.list-tbl tbody tr')
        await (await rows[5].query_selector('.open-btn')).click(); await pg.wait_for_timeout(1200)
        out=[]
        for a,bb in [('カテ記録','PCI'),('PCI','カンファレンス'),('カンファレンス','CAG/LVG'),('CAG/LVG','MACE')]:
            await nav(pg,a)
            await pg.evaluate("document.querySelector('.main').scrollTop=300"); await pg.wait_for_timeout(150)
            s1=await pg.evaluate("[document.querySelector('.main').scrollTop, document.querySelector('.main').scrollHeight, document.querySelector('.main').clientHeight]")
            await nav(pg,bb)
            s2=await pg.evaluate("[document.querySelector('.main').scrollTop, document.querySelector('.main').scrollHeight, document.querySelector('.main').clientHeight]")
            out.append([a,s1,bb,s2])
        print(json.dumps(out,ensure_ascii=False))
        await b.close()
asyncio.run(main())
