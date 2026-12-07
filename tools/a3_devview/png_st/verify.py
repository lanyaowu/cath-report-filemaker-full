import asyncio, json
from playwright.async_api import async_playwright
URL='file:///mnt/user-data/uploads/cathreport/demo/cath-report-demo.html'
R={}
async def nav(pg,n):
    await pg.click(f'.sidenav .nav-item > button:first-child >> text="{n}"'); await pg.wait_for_timeout(600)
async def modal(pg): return await pg.query_selector('.modal-f') is not None
async def btn(pg,label):
    for x in await pg.query_selector_all('.modal-f button'):
        if (await x.inner_text()).strip()==label: await x.click(); await pg.wait_for_timeout(500); return True
async def tab(pg): return await pg.evaluate("(document.querySelector('.main .tabs .tab.active')||{}).innerText")
async def hdr(pg): return await pg.evaluate("(document.querySelector('.hdr-patient')||{}).innerText?.slice(0,60)")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=ja-JP'])
        ctx=await b.new_context(viewport={'width':1600,'height':900},locale='ja-JP',device_scale_factor=1.5); pg=await ctx.new_page()
        await pg.add_init_script('window.print=()=>{}')
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        await (await pg.query_selector_all('.login-demo tr'))[1].click(); await pg.click('.login-btn'); await pg.wait_for_timeout(1500)
        R['list_side_disabled']=await pg.evaluate("[...document.querySelectorAll('.sidenav .nav-item.disabled')].length")
        rows=await pg.query_selector_all('.list-tbl tbody tr')
        await (await rows[5].query_selector('.open-btn')).click(); await pg.wait_for_timeout(1200)
        R['after_open_screen_tab']=await tab(pg); R['hdr1']=await hdr(pg)
        # tab reset
        await nav(pg,'PCI'); await pg.click('.main .tabs .tab >> text="Device"'); await pg.wait_for_timeout(500)
        R['pci_tab_set']=await tab(pg)
        await pg.screenshot(path='pci_device.png')
        await nav(pg,'CAG/LVG'); await nav(pg,'PCI'); R['pci_tab_after_switch']=await tab(pg)
        # record nav keeps tab
        await pg.click('.main .tabs .tab >> text="Device"'); await pg.wait_for_timeout(400)
        await pg.click('.nav-rec button[title="次"]'); await pg.wait_for_timeout(1200)
        R['pci_tab_after_next_record']=await tab(pg); R['hdr_next']=await hdr(pg)
        R['screen_after_next']=await pg.evaluate("(document.querySelector('.sidenav .nav-item.active')||{}).innerText")
        # scroll
        await nav(pg,'カテ記録')
        await pg.evaluate("document.querySelector('.main').scrollTop=500"); await pg.wait_for_timeout(200)
        R['scroll_before']=await pg.evaluate("document.querySelector('.main').scrollTop")
        await nav(pg,'CAG/LVG'); R['scroll_after_switch']=await pg.evaluate("document.querySelector('.main').scrollTop")
        await pg.evaluate("document.querySelector('.main').scrollTop=0")
        # go list clean → draft kept
        await pg.click('.tb-left button >> text="一覧"') if await pg.query_selector('.tb-left button >> text="一覧"') else await nav(pg,'一覧')
        await pg.wait_for_timeout(600)
        R['list_side_disabled_with_draft']=await pg.evaluate("[...document.querySelectorAll('.sidenav .nav-item.disabled')].length")
        # filter persists
        await pg.fill('#list-search','大動'); await pg.wait_for_timeout(300)
        await nav(pg,'集計'); await nav(pg,'一覧')
        R['filter_after_switch']=await pg.input_value('#list-search')
        await nav(pg,'カテ記録'); R['hdr_back']=await hdr(pg)
        # dirty guard + cancel highlight carries
        await pg.fill('[data-path="report.cathRecord.body.height"]','161'); await pg.wait_for_timeout(200)
        R['save_btn_dirty']=await pg.evaluate("document.querySelector('.tb-save').className")
        await nav(pg,'CAG/LVG'); R['guard_modal']=await modal(pg)
        await pg.screenshot(path='guard.png')
        await btn(pg,'キャンセル')
        R['changed_count']=await pg.evaluate("document.querySelectorAll('.changed').length")
        await pg.screenshot(path='changed.png')
        await nav(pg,'CAG/LVG'); await btn(pg,'取消')
        R['after_discard_screen']=await pg.evaluate("(document.querySelector('.sidenav .nav-item.active')||{}).innerText")
        await nav(pg,'カテ記録'); R['height_after_discard']=await pg.input_value('[data-path="report.cathRecord.body.height"]')
        await pg.screenshot(path='sidenav_full.png', clip={'x':0,'y':0,'width':1600,'height':900})
        await b.close()
    print(json.dumps(R,ensure_ascii=False,indent=1))
asyncio.run(main())
