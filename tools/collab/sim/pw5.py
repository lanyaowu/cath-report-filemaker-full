import asyncio
from pwlib import *
SEL='.screen-body input[type=text], .screen-body input:not([type]), .screen-body textarea'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        A = await ctx(b,'suzuki')
        await A.locator('tr', has_text='循環 器子').locator('.open-btn').click(); await A.wait_for_timeout(900)
        await A.locator(SEL).nth(5).fill('SAP（2回押し）')
        await A.evaluate("(()=>{const b=document.querySelector('.tb-save'); b.click(); b.click();})()")
        await A.wait_for_timeout(600)
        await A.screenshot(path='/home/claude/shots/d1_double.png')
        print(await A.locator('.toast').all_inner_texts())
        await b.close()
asyncio.run(main())
