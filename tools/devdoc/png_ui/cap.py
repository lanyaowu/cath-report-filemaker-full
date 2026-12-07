import asyncio, json, sys
from playwright.async_api import async_playwright
URL='file:///mnt/user-data/uploads/cathreport/demo/cath-report-demo.html'
HELP=r'''
window.leaf=(t,mode)=>[...document.querySelectorAll('body *')].filter(e=>{const s=(e.innerText||e.textContent||'').trim();
  if(!s||e.offsetParent===null&&getComputedStyle(e).position!=='fixed')return false;
  const ok=mode==='start'?s.startsWith(t):mode==='has'?s.includes(t):s===t; if(!ok)return false;
  return ![...e.children].some(c=>{const z=(c.innerText||'').trim();return mode==='start'?z.startsWith(t):mode==='has'?z.includes(t):z===t})});
window.rr=e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
window.RT=(t,up,idx,mode)=>{const xs=leaf(t,mode||'eq');const e=xs[idx||0];if(!e)return null;return rr(up?(e.closest(up)||e):e)};
window.RTA=(t,up,mode)=>leaf(t,mode||'eq').map(e=>rr(up?(e.closest(up)||e):e));
window.RS=(s,idx)=>rr(document.querySelectorAll(s)[idx||0]);
window.RSA=(s)=>[...document.querySelectorAll(s)].map(rr);
'''
OUT={}
class Shot:
    def __init__(s,pg): s.pg=pg
    async def h(s): await s.pg.evaluate(HELP)
    async def rt(s,t,up='.f',idx=0,mode='eq'):
        await s.h(); r=await s.pg.evaluate('([t,u,i,m])=>RT(t,u,i,m)',[t,up,idx,mode])
        if r is None: print('  !! not found',t); 
        return r
    async def rta(s,t,up='.f',mode='eq'):
        await s.h(); return await s.pg.evaluate('([t,u,m])=>RTA(t,u,m)',[t,up,mode])
    async def rs(s,sel,idx=0):
        await s.h(); r=await s.pg.evaluate('([a,i])=>RS(a,i)',[sel,idx])
        if r is None: print('  !! no sel',sel)
        return r
    async def rsa(s,sel):
        await s.h(); return await s.pg.evaluate('(a)=>RSA(a)',sel)
    async def js(s,code): await s.h(); return await s.pg.evaluate(code)
def union(rs):
    rs=[r for r in rs if r]; x0=min(r[0] for r in rs); y0=min(r[1] for r in rs); x1=max(r[0]+r[2] for r in rs); y1=max(r[1]+r[3] for r in rs)
    return [x0,y0,x1-x0,y1-y0]
async def snap(pg,name,clip,marks,pad=6):
    x,y,w,h=clip; x-=pad;y-=pad;w+=2*pad;h+=2*pad
    await pg.screenshot(path=f'cap/{name}.png',clip={'x':x,'y':y,'width':w,'height':h})
    ms=[]
    for m in marks:
        rects=[r for r in m['r'] if r]
        ms.append({**m,'r':[[r[0]-x,r[1]-y,r[2],r[3]] for r in rects]})
    OUT[name]={'w':w,'h':h,'marks':ms}; print('shot',name,int(w),int(h),[ (m['n'],len(m['r'])) for m in ms])
def M(n,kind,*rects,label=''): return {'n':n,'k':kind,'r':[r for r in rects],'label':label}
def ML(n,kind,rects,label=''): return {'n':n,'k':kind,'r':list(rects),'label':label}

async def openrow(pg,row):
    await pg.click('.sidenav .nav-item > button:first-child >> text="一覧"'); await pg.wait_for_timeout(600); await discard(pg)
    rows=await pg.query_selector_all('.list-tbl tbody tr')
    await (await rows[row].query_selector('.open-btn')).click(); await pg.wait_for_timeout(1000)
async def nav(pg,n):
    await pg.click(f'.sidenav .nav-item > button:first-child >> text="{n}"'); await pg.wait_for_timeout(700)
async def tab(pg,i):
    await pg.evaluate(f'document.querySelectorAll(".tabs")[0].querySelectorAll(".tab")[{i}].click()'); await pg.wait_for_timeout(700)
async def fill(pg,path,v):
    await pg.fill(f'[data-path="{path}"]',v)
async def radio(pg,path,v):
    await pg.click(f'[data-path="{path}"] input[value="{v}"]')
async def discard(pg):
    # dirty-guard dialog when navigating
    b=await pg.query_selector_all('.modal-f button')
    for x in b:
        t=await x.inner_text()
        if t.strip()=='取消': await x.click(); await pg.wait_for_timeout(500); return

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=ja-JP'])
        ctx=await b.new_context(viewport={'width':1600,'height':1700},locale='ja-JP',device_scale_factor=2); pg=await ctx.new_page()
        S=Shot(pg)
        await pg.add_init_script('window.print=()=>{}')
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        await (await pg.query_selector_all('.login-demo tr'))[1].click(); await pg.click('.login-btn'); await pg.wait_for_timeout(1500)
        # ---------- list (age)
        await S.h()
        lst=await S.rs('.list-tbl')
        hdr=await S.rs('.list-tbl thead')
        clip=[lst[0],lst[1],lst[2],min(lst[3],hdr[3]+5*32)]
        agecol=await S.js('''(()=>{const th=[...document.querySelectorAll('.list-tbl thead th')];const i=th.findIndex(e=>e.innerText.trim()==='年齢');
           const cells=[th[i],...[...document.querySelectorAll('.list-tbl tbody tr')].slice(0,5).map(r=>r.children[i])];return cells.map(rr)})()''')
        await snap(pg,'list',clip,[ML(3,'view',[union(agecol)])])
        # ---------- cath record
        await openrow(pg,5); await nav(pg,'カテ記録')
        a=union([await S.rs('section.hdr-patient'),await S.rs('section.tone-slate')])
        await snap(pg,'cath_exam',a,[
            M(0,'in',await S.rt('施行日'),await S.rt('生年月日'),await S.rt('手技開始'),await S.rt('終了')),
            M(3,'view',await S.rt('年齢')), M(4,'view',await S.rt('手技時間'))])
        lp=await S.rs('section.labs-panel'); lg=await S.rs('.lab-grid')
        await snap(pg,'cath_labs',[lp[0],lp[1],lp[2],lg[1]+lg[3]-lp[1]+4],[
            M(0,'in',await S.rt('身長'),await S.rt('体重'),await S.rt('GFR')),
            M(1,'view',await S.rt('BSA')), M(2,'view',await S.rt('BMI')),
            M(19,'abn',await S.rt('AST'),await S.rt('LDH'),await S.rt('Cr'),await S.rt('HbA1c(NGSP)'))])
        # ---------- CAG / LVG (row3)
        await openrow(pg,3); await nav(pg,'CAG/LVG'); await tab(pg,0)
        tb=await S.js('rr(document.querySelector("td.jcs-c").closest("table"))')
        jcs=await S.rsa('td.jcs-c'); jh=await S.js('(()=>{const td=document.querySelector("td.jcs-c");const i=[...td.parentElement.children].indexOf(td);const th=td.closest("table").querySelector("thead tr:last-child");return null})()')
        hdrrow=await S.js('rr(document.querySelector("td.jcs-c").closest("table").querySelector("thead"))')
        inrow=await S.js('(()=>{const tr=document.querySelector("td.jcs-c").closest("tr");const c=[...tr.children].filter(x=>!x.classList.contains("jcs-c"));return rr(tr)})()')
        await snap(pg,'cag',tb,[M(0,'in',inrow),ML(11,'view',[union(jcs)])])
        await tab(pg,1)
        await pg.click('button:has-text("SV・EF")'); await pg.wait_for_timeout(500)
        lv=await S.rt('LVEDV','section.panel'); lv=[lv[0],lv[1],830,lv[3]]
        btn=await S.rt('SV・EF','button',0,'has')
        await snap(pg,'lvg',lv,[
            M(0,'in',await S.rt('LVEDV'),await S.rt('LVESV'),await S.rt('HR')),
            M(1,'act',btn),
            ML(9,'save',[await S.rt(k) for k in ['LVEDVI','LVESVI','LVSV','LVSVI','LVEF','CO','CI']])])
        # ---------- IVUS (row4)
        await openrow(pg,4); await nav(pg,'Pressure/IVUS'); await tab(pg,1)
        P='report.pressureIvus.lesions.0.pre.'
        for k,v in [('vesselCSA.lesion','12.5'),('lumenCSA.lesion','4.1'),('maxPT.lesion','1.3'),('minPT.lesion','0.4'),
                    ('vesselCSA.proximal','13.8'),('lumenCSA.proximal','8.2'),('maxPT.proximal','0.9'),('minPT.proximal','0.3'),
                    ('vesselCSA.distal','9.6'),('lumenCSA.distal','6.0'),('maxPT.distal','0.8'),('minPT.distal','0.4')]:
            await fill(pg,P+k,v)
        await pg.click('button:has-text("派生値を算出")'); await pg.wait_for_timeout(500)
        t=await S.rs('table.ivus-tbl'); bt=await S.rt('派生値を算出','button',0,'has')
        rowof=lambda lab: S.rt(lab,'tr',0,'start')
        await snap(pg,'ivus',union([t,bt]),[
            M(0,'in',await rowof('血管CSA'),await rowof('内腔CSA'),await rowof('最大プラーク厚'),await rowof('最小プラーク厚')),
            M(1,'act',bt),
            M(10,'save',await rowof('プラークCSA'),await rowof('プラーク面積率'),await rowof('偏心率'))])
        # ---------- Pressure (row6)
        await openrow(pg,6); await nav(pg,'Pressure/IVUS'); await tab(pg,0)
        tb=await S.rt('Baseline Pd/Pa','table',0,'eq'); q=await S.rt('QCA','tr')
        hd=await S.rt('Hyperemic DFR','tr')
        await snap(pg,'pressure',[tb[0],tb[1],tb[2],hd[1]+hd[3]-tb[1]],[
            ML(20,'abn',await S.rsa('.ivus-wrap .abn, table .abn'))])
        # ---------- PCI (row5)
        await openrow(pg,5); await nav(pg,'PCI'); await tab(pg,0)
        top=await S.rs('.pb-top')
        await snap(pg,'pci_basic',top,[M(5,'view',await S.rt('Door to Balloon Time','.f',0,'start'))])
        await tab(pg,7)
        al=await S.rs('.ami-layout')
        ins=await S.js('[...document.querySelectorAll(".ami-layout .f")].filter(f=>f.querySelector("input")).map(rr)')
        await snap(pg,'ami',al,[ML(0,'in',ins),
            M(5,'view',await S.rt('入電 − 病院着時間'),await S.rt('Onset to balloon時間'),await S.rt('病院着 − カテ室入室時間')),
            M(5,'abn',await S.rt('Door to balloon時間')),
            M(6,'act',await S.rt('STEMI時間経過シート','button',0,'has'))])
        await pg.click('button:has-text("STEMI時間経過シート")'); await pg.wait_for_timeout(700)
        md=await S.rs('.modal')
        await snap(pg,'ami_sheet',md,[M(6,'view',await S.rs('.modal .modal-b, .modal table'))])
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        cl=await pg.query_selector_all('.modal button'); 
        for x in cl:
            if (await x.inner_text()).strip() in ('閉じる','×','✕'): await x.click(); break
        await pg.wait_for_timeout(400)
        # morph
        await tab(pg,1)
        await fill(pg,'report.pci.lesions.0.type','B1'); await pg.keyboard.press('Tab')
        await radio(pg,'report.pci.lesions.0.morph.cto','yes'); await pg.wait_for_timeout(400)
        pn=await S.rt('Type（ACC/AHA）','table',0,'start') or await S.rt('Type','table',0,'start')
        tech=await S.rt('Technique','tr')
        morphrows=[await S.rt(k,'tr') for k in ['Eccentricity','Calcification','Bifurcation','Irregular','Thrombus','CTO','Angulation','Length']]
        await snap(pg,'morph',[pn[0],pn[1],440,tech[1]+tech[3]-pn[1]],[
            ML(0,'in',[union([r for r in morphrows if r])]),
            M(14,'sug',await S.rs('.suggest')),
            M(0,'in',await S.rt('Pre Ref ,%,MLD','tr',0,'start') or await S.rt('Pre Ref','tr',0,'start'),await S.rt('Post Ref','tr',0,'start'))])
        # bif/cto
        await tab(pg,3)
        J='report.pci.lesions.0.cto.jcto.'
        for k,v in [('blunt','yes'),('calc','yes'),('bend','no'),('len20','yes'),('retry','no')]:
            try: await radio(pg,J+k,v)
            except Exception as e: print('radio fail',k,e)
        await pg.wait_for_timeout(300)
        await pg.click('button:has-text("病変の最大値を反映")'); await pg.wait_for_timeout(300)
        ct=await S.rt('<CTO>','table',0,'has') 
        js=await S.js('[...document.querySelectorAll("[data-path*=\\"cto.jcto\\"]")].map(e=>rr(e.closest("tr")))')
        sc=await S.rt('J-CTO スコア（病変）','tr',0,'start'); ca=await S.rt('CTO Score（J-CTO・手技全体）','.row',0,'start')
        du=await S.js('rr(document.querySelector("[data-path$=\\"cto.duration\\"]").closest("tr"))')
        print('ctotable',ct, 'sc',sc,'ca',ca)
        reg=union([union(js),sc,ca,du])
        await snap(pg,'cto',[reg[0]-4,reg[1]-30,620,reg[3]+34],[ML(0,'in',[union(js)]),M(15,'sug',sc),
            M(15,'save',await S.rt('CTO Score（J-CTO・手技全体）','.f',0,'start')),M(0,'act',await S.rt('病変の最大値を反映','button')),M(16,'mig',du)])
        # jpci
        await tab(pg,5)
        sg=await S.rs('.jpci .suggest')
        stbl=await S.js('rr(document.querySelector(".jpci .suggest").closest("table"))')
        d2=await S.rt('Door to balloon Time','.f',0,'start') or await S.rt('Door to balloon','.f',0,'start')
        h=await S.rt('<PCI病変情報>','div',0,'has'); nt=await S.rt('病変性状・使用機器は','div',0,'start')
        u=union([stbl,nt or stbl]); top=u[1]-30
        await snap(pg,'jpci_les',[u[0],top,u[2],u[1]+u[3]-top],[M(13,'sug',sg),M(0,'in',await S.js('rr(document.querySelector(".jpci .suggest").closest("td").previousElementSibling)'))])
        await snap(pg,'jpci_d2b',[d2[0]-2,d2[1]-4,d2[2]+190,d2[3]+26],[M(5,'view',d2)])
        # risk
        await tab(pg,6)
        R='report.pci.risk.'
        for k in ['hbrMinor.age75','hbrMinor.ckdModerate','credo.age75','credo.ckd','credo.hf','credo.anemia']:
            await pg.check(f'[data-path="{R+k}"]')
        await pg.wait_for_timeout(300)
        hb=await S.rt('High Bleeding Risk:','.f',0,'start'); cr=await S.rt('血栓リスクスコア','.f',0,'start')
        chks=await S.js('[...document.querySelectorAll("[data-path*=\\"risk.hbr\\"]")].map(e=>rr(e.closest("label")||e))')
        cchk=await S.js('[...document.querySelectorAll("[data-path*=\\"risk.credo\\"]")].map(e=>rr(e.closest("tr")||e))')
        await snap(pg,'risk',await S.rs('.risk-layout'),[ML(0,'in',[union(chks),union(cchk)]),M(17,'abn',hb),M(18,'abn',cr)])
        # confirm dialog
        await pg.click('.badge-status'); await pg.wait_for_timeout(600)
        md=await S.rs('.modal')
        l1=await S.js('(()=>{const p=[...document.querySelectorAll(".confirm-list p")];const a=p.find(x=>x.innerText.startsWith("次の項目"));return a?rr(a.nextElementSibling):null})()')
        l2=await S.js('(()=>{const p=[...document.querySelectorAll(".confirm-list p")];const a=p.find(x=>x.innerText.startsWith("自動判定"));return a?rr(a.nextElementSibling):null})()')
        print(await pg.inner_text('.modal'))
        await snap(pg,'confirm',md,[M(21,'chk',l1),M(22,'chk',l2)])
        for x in await pg.query_selector_all('.modal button'):
            if 'キャンセル' in await x.inner_text(): await x.click(); break
        await pg.wait_for_timeout(300)
        # PCPS
        await nav(pg,'PCPS'); await discard(pg)
        pp=await S.rt('心停止 − PCPS開始時間','section.panel')
        ins=[await S.js('(()=>{const L=leaf("%s","%s")[0];return L?rr(L.closest(".f")||L):null})()'%(k,m)) for k,m in [('心停止時間','start'),('病院着','eq'),('カテ室入室時間','eq'),('PCPS開始時間','eq')]]
        c3=await S.rt('カテ室入室時間 − PCPS開始時間')
        await snap(pg,'pcps',[pp[0],pp[1],pp[2],c3[1]+c3[3]-pp[1]+8],[ML(0,'in',ins),M(7,'view',await S.rt('心停止 − PCPS開始時間'),await S.rt('病院着 − PCPS開始時間'),await S.rt('カテ室入室時間 − PCPS開始時間')),
              M(6,'act',await S.rt('PCPS時間経過シート','button',0,'has'))])
        # MACE
        await nav(pg,'MACE'); await discard(pg)
        await pg.click('button:has-text("施行日を反映")'); await pg.wait_for_timeout(200)
        await fill(pg,'report.mace.0.lastVisit','2026-12-01')
        await pg.check('[data-path="report.mace.0.revasc.checked"]'); await fill(pg,'report.mace.0.revasc.date','2026-11-28')
        await pg.wait_for_timeout(300)
        mc=await S.rs('.mace')
        await pg.click('.mace .small'); await pg.wait_for_timeout(200)
        days=await S.js('leaf("PCI後経過日数","eq").map(e=>e.closest(".f")).filter(f=>f&&f.innerText.replace("PCI後経過日数","").trim()).map(rr)')
        rv=await S.js("rr(document.querySelector('[data-path=\"report.mace.0.revasc.date\"]').closest('.f'))")
        lv2=await S.js("rr(document.querySelector('[data-path=\"report.mace.0.lastVisit\"]').closest('.f'))")
        await snap(pg,'mace',[mc[0],mc[1],mc[2],min(mc[3],520)],[M(0,'in',await S.rt('PCI行った日付'),lv2,rv),
            M(0,'act',await S.rt('施行日を反映','button')),ML(8,'view',days)])
        # stats
        await nav(pg,'集計'); await discard(pg)
        sc=await S.rs('.screen')
        await snap(pg,'stats',[sc[0],sc[1],sc[2],min(sc[3],420)],[M(23,'chk',await S.js('rr(leaf("D2B中央値","eq")[0].parentElement)'),await S.js('rr(leaf("病変成功率","eq")[0].parentElement)'))])
        # conference prev pci (row0)
        await openrow(pg,0); await discard(pg); await nav(pg,'カンファレンス'); await tab(pg,1)
        pv=await S.rt('当院PCI歴（自動）','section.panel',0,'start')
        await snap(pg,'conf_prev',pv,[M(24,'chk',await S.js('rr(leaf("当院PCI歴（自動）","start")[0].closest("section").querySelector("table"))'))])
        # extra: CAG vessels (row3), device final (row5), restudy (row0)
        await openrow(pg,3); await discard(pg); await nav(pg,'CAG/LVG'); await tab(pg,0)
        await pg.click('button:has-text("所見から算出")'); await pg.wait_for_timeout(300)
        vb=await S.rs('.vessel-box')
        await snap(pg,'cag_vessel',vb,[M(25,'save',await S.rt('病変枝数'),*(await S.js("[...document.querySelectorAll('.vessel-box .chk')].map(rr)"))),M(0,'act',await S.rt('所見から算出','button'))])
        await openrow(pg,5); await discard(pg); await nav(pg,'PCI'); await tab(pg,2)
        await pg.click('button.get-btn:has-text("算出")'); await pg.wait_for_timeout(300)
        fr=await S.js("(()=>{const L=leaf('最終Balloon径','start')[0];return rr(L.closest('tr'))})()")
        dv=await S.js("[...document.querySelectorAll('[data-path*=\"device.items\"]')].filter(e=>/size|length|pressure|category/.test(e.getAttribute('data-path'))).map(e=>rr(e.closest('tr')))")
        tbl=await S.js("(()=>{const L=leaf('最終Balloon径','start')[0];return rr(L.closest('table'))})()")
        top=min(r[1] for r in dv) if dv else fr[1]-200
        await snap(pg,'device_final',[tbl[0],tbl[1],460,fr[1]+fr[3]-tbl[1]],[ML(0,'in',[union(dv)] if dv else []),M(26,'save',fr),M(0,'act',await S.js("rr([...document.querySelectorAll('button.get-btn')].find(b=>b.innerText.trim()==='算出'))"))])
        await openrow(pg,0); await discard(pg); await nav(pg,'Restudy')
        await pg.click('button:has-text("前回PCI病変を取込")'); await pg.wait_for_timeout(400)
        rp=await S.rt('前回PCIからの期間','section.panel')
        pp=await S.js("[...document.querySelectorAll('[data-path*=\"prevPct\"]')].map(rr)")
        await snap(pg,'restudy',rp,[M(0,'act',await S.rt('前回PCI病変を取込','button',0,'start')),M(27,'save',await S.rt('前回PCIからの期間'),union(pp[:5]))])
        # print report (row5)
        await openrow(pg,5); await discard(pg)
        await pg.click('button:has-text("検査報告書")'); await pg.wait_for_timeout(1500)
        await S.h()
        td=lambda t,m='has': S.js("(()=>{const x=[...document.querySelectorAll('.rp td')].filter(e=>e.innerText.includes('%s'));return x.length?rr(x[0]):null})()"%t)
        jc=await S.js("(()=>{const th=[...document.querySelectorAll('.rp th')].find(e=>e.innerText.trim()==='JCS 区分');if(!th)return [];const i=[...th.parentElement.children].indexOf(th);const tb=th.closest('table');return [rr(th),...[...tb.querySelectorAll('tbody tr')].map(r=>rr(r.children[i]))]})()")
        pre=await S.js("(()=>{const th=[...document.querySelectorAll('.rp th')].find(e=>e.innerText.startsWith('狭窄度 術前'));const i=[...th.parentElement.children].indexOf(th);const r=th.closest('table').querySelector('tbody tr');return [rr(r.children[i]),rr(r.children[i-2]),rr(r.children[[...th.parentElement.children].length-1])]})()")
        await snap(pg,'print',await S.rs('.rp'),[M(3,'view',await td('男性・')),M(1,'view',await td('BSA')),M(4,'view',await td('（110分）')),
            ML(11,'view',[union(jc)]),M(12,'view',pre[0]),M(14,'sug',pre[1]),M(13,'sug',pre[2])])
        await b.close()
    json.dump(OUT,open('cap/marks.json','w'),ensure_ascii=False,indent=1)
asyncio.run(main())
