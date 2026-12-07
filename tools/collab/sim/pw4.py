import asyncio
from pwlib import *
SEL='.screen-body input[type=text], .screen-body input:not([type]), .screen-body textarea'
D='/home/claude/shots/'
KANA="input[value='コウソク ジロウ']"
async def shot(pg, name):
    await pg.wait_for_timeout(350); await pg.screenshot(path=D+name+'.png')
async def openrep(pg, name):
    await pg.locator('tr', has_text=name).locator('.open-btn').click(); await pg.wait_for_timeout(900)
async def toast(pg):
    try: return await pg.locator('.toast').first.inner_text(timeout=1500)
    except: return '(no toast)'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        # --- P: 患者は保存・レポートは 409 → 再保存で患者が 409
        A = await ctx(b,'suzuki'); B = await ctx(b,'yamada')
        await openrep(A,'梗塞 次郎'); await openrep(B,'梗塞 次郎')
        kana = A.locator('.screen input').filter(has=None)
        idx = await A.evaluate("[...document.querySelectorAll('.screen input')].findIndex(e=>e.value==='コウソク ジロウ')")
        await A.locator('.screen input').nth(idx).fill('コウソク ジロウ（旧姓 梗塞）')
        await A.locator(SEL).nth(7).fill('A: 秘書の入力')
        await B.locator(SEL).nth(5).fill('AMI（前壁）')
        await B.click('.tb-save'); await B.wait_for_timeout(250); print('B save:', await toast(B))
        await A.click('.tb-save'); await A.wait_for_timeout(250); print('A save1:', await toast(A)); await shot(A,'p1_A_save1')
        await A.wait_for_timeout(5500)
        await A.click('.tb-save'); await A.wait_for_timeout(250); print('A save2:', await toast(A)); await shot(A,'p2_A_save2')
        await b.close()
        # --- L: Local Storage 版で同じブラウザの 2 タブ
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        c = await b.new_context(viewport={'width':1600,'height':900}, locale='ja-JP')
        async def lpage(user):
            pg = await c.new_page(); await pg.goto('file:///mnt/user-data/uploads/cathreport/demo/cath-report-demo.html'); await pg.wait_for_selector('#login-user')
            await pg.fill('#login-user', user); await pg.fill('#login-pass', 'demo-'+user); await pg.click('.login-btn'); await pg.wait_for_timeout(2500)
            return pg
        T1 = await lpage('hisho'); T2 = await lpage('yamada')
        await openrep(T1,'大動 脈男'); await openrep(T2,'大動 脈男')
        await T1.locator(SEL).nth(5).fill('タブ1の入力'); await T1.click('.tb-save'); await T1.wait_for_timeout(250); print('T1:', await toast(T1))
        await T2.locator(SEL).nth(7).fill('タブ2の入力'); await T2.click('.tb-save'); await T2.wait_for_timeout(250); print('T2:', await toast(T2)); await shot(T2,'l1_T2_saved')
        await T1.wait_for_timeout(2500); await T1.click('.tb-home'); await T1.wait_for_timeout(300); await openrep(T1,'大動 脈男')
        print('T1 reopen disease=', await T1.locator(SEL).nth(5).input_value(), 'plan=', await T1.locator(SEL).nth(7).input_value())
        await b.close()
asyncio.run(main())
