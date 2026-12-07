import asyncio
from pwlib import *
SEL='.screen-body input[type=text], .screen-body input:not([type]), .screen-body textarea'
D='/home/claude/shots/'
async def shot(pg, name, clip=None):
    await pg.wait_for_timeout(350)
    await pg.screenshot(path=D+name+'.png', clip=clip)
async def openrep(pg, name):
    await pg.locator('tr', has_text=name).locator('.open-btn').click(); await pg.wait_for_timeout(900)
async def toast(pg):
    try: return await pg.locator('.toast').first.inner_text(timeout=1500)
    except: return '(no toast)'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        A = await ctx(b,'suzuki'); B = await ctx(b,'yamada')
        await openrep(A,'大動 脈男'); await openrep(B,'大動 脈男')
        await shot(B,'s01_B_open')
        await A.locator(SEL).nth(5).fill('AMI（下壁）')
        await shot(A,'s02_A_dirty')
        await A.click('.tb-save'); await A.wait_for_timeout(200); print('A save:', await toast(A)); await shot(A,'s03_A_saved')
        await B.locator(SEL).nth(7).fill('内服加療継続。2週後に外来で再評価')
        await B.click('.tb-save'); await B.wait_for_timeout(250); print('B save:', await toast(B)); await shot(B,'s04_B_conflict')
        print('B dirty btn:', await B.locator('.tb-save').inner_text())
        await B.wait_for_timeout(5500)
        await B.click('.tb-home'); await shot(B,'s05_B_navconfirm')
        await B.get_by_role('button', name='キャンセル').click(); await shot(B,'s06_B_yellow')
        await B.click('.tb-home'); await B.get_by_role('button', name='取消').click(); await B.wait_for_timeout(500)
        await openrep(B,'大動 脈男'); await shot(B,'s07_B_reloaded')
        print('B after reload: disease=', await B.locator(SEL).nth(5).input_value(), ' plan=', await B.locator(SEL).nth(7).input_value())
        await B.locator(SEL).nth(7).fill('内服加療継続。2週後に外来で再評価')
        await B.click('.tb-save'); await B.wait_for_timeout(250); print('B resave:', await toast(B)); await shot(B,'s08_B_resaved')
        await B.wait_for_timeout(2500)
        # 医師が確定
        await B.click('.badge-status'); await B.wait_for_timeout(400)
        if await B.get_by_role('button', name='このまま確定する').count(): await shot(B,'s09a_B_confirmcheck'); await B.get_by_role('button', name='このまま確定する').click()
        await B.click('.tb-save'); await B.wait_for_timeout(250); print('B confirm save:', await toast(B)); await shot(B,'s09_B_confirmed')
        # 秘書は古い版のまま編集して保存
        await A.wait_for_timeout(500)
        await A.locator(SEL).nth(6).fill('急性心筋梗塞')
        await A.click('.tb-save'); await A.wait_for_timeout(250); print('A save after confirm:', await toast(A)); await shot(A,'s10_A_conflict')
        await A.wait_for_timeout(5500)
        await A.click('.tb-home'); await A.get_by_role('button', name='取消').click(); await A.wait_for_timeout(500)
        await shot(A,'s11_A_list_stale')
        await openrep(A,'大動 脈男'); await shot(A,'s12_A_locked')
        print('A status btn disabled:', await A.locator('.badge-status').is_disabled(), await A.locator('.badge-status').get_attribute('title'))
        # 閲覧者
        V = await ctx(b,'view'); await openrep(V,'大動 脈男'); await shot(V,'s14_V_view')
        print('V save disabled:', await V.locator('.tb-save').is_disabled())
        await b.close()
asyncio.run(main())
