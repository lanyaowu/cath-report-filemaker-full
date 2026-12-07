"""共同作業（同時編集）資料の共通部品：A4 縦（tools/devdoc/common.py と同じ体裁）・A3 横（tools/a3_devview/common.py と同じ体裁）"""
import html, pathlib, re, subprocess, json
HERE = pathlib.Path(__file__).parent
OUT = HERE / 'out'; OUT.mkdir(exist_ok=True)
IMG = HERE / 'img'
DATE = '2026-12-07'
F = 'Noto Sans CJK JP'
C = lambda s: f'<code>{html.escape(s, quote=False)}</code>'

def esc(s): return html.escape(str(s), quote=False)

def img(n, st='width:100%'): return f'<img class="shot" src="{(IMG / n).as_uri()}" style="{st}">'

def dot_svg(dot):
    r = subprocess.run(['dot', '-Tsvg'], input=dot.encode('utf-8'), capture_output=True, check=True)
    s = r.stdout.decode('utf-8'); return s[s.index('<svg'):]

def mmd_svg(src, name):
    d = OUT / 'mmd'; d.mkdir(exist_ok=True)
    (d / f'{name}.mmd').write_text(src, encoding='utf-8')
    cfg = d / 'cfg.json'
    cfg.write_text(json.dumps({'theme': 'neutral', 'fontFamily': F, 'themeVariables': {'noteBkgColor': '#fff8e1', 'noteTextColor': '#3a3a3a', 'noteBorderColor': '#d8b46a', 'fontFamily': F},
        'sequence': {'actorFontFamily': F, 'messageFontFamily': F, 'noteFontFamily': F, 'mirrorActors': False, 'wrap': True, 'messageFontSize': 13, 'noteFontSize': 12, 'actorFontSize': 14, 'boxMargin': 6}}), encoding='utf-8')
    pp = d / 'pp.json'; pp.write_text(json.dumps({'args': ['--no-sandbox'], 'executablePath': '/usr/bin/google-chrome'}), encoding='utf-8')
    subprocess.run(['mmdc', '-i', str(d / f'{name}.mmd'), '-o', str(d / f'{name}.svg'), '-c', str(cfg), '-p', str(pp), '-b', 'transparent'], check=True, capture_output=True)
    s = (d / f'{name}.svg').read_text(encoding='utf-8'); return s[s.index('<svg'):]

def table(head, rows, cls=None, widths=None):
    cls = cls or [''] * len(head)
    cg = '<colgroup>' + ''.join(f'<col style="width:{w}">' if w else '<col>' for w in widths) + '</colgroup>' if widths else ''
    h = ''.join(f'<th class="{c}">{x}</th>' for x, c in zip(head, cls))
    b = ''.join('<tr>' + ''.join(f'<td class="{c}">{x}</td>' for x, c in zip(r, cls)) + '</tr>' for r in rows)
    return f'<table>{cg}<tr>{h}</tr>{b}</table>'

def fig(svg, cap, width=None):
    st = f' style="width:{width};margin:0 auto"' if width else ''
    return f'<div class="fig"><div{st}>{svg}</div></div><div class="cap">{cap}</div>'

def shot(n, cap, width='100%'):
    return f'<div class="fig">{img(n, f"width:{width}")}</div><div class="cap">{cap}</div>'

def _pdf(hp, pdf):
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', hp.as_uri()],
                   check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)

# ---------------------------------------------------------------- A4
A4CSS = f'''
@page {{ size: A4 portrait; margin: 16mm 15mm 16mm 15mm;
  @bottom-center {{ content: counter(page) " / " counter(pages); font: 8pt "{F}"; color: #7a8a91; }}
  @top-right {{ content: "DOCTITLE"; font: 7.5pt "{F}"; color: #9aa6ab; }} }}
@page :first {{ @bottom-center {{ content: none; }} @top-right {{ content: none; }} }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; font-family: "{F}", sans-serif; color: #23323a; font-size: 9.6pt; line-height: 1.62; }}
h1 {{ font-size: 17pt; color: #1f3b57; border-bottom: 2.5px solid #1f3b57; padding-bottom: 1.5mm; margin: 0 0 4mm; break-before: page; }}
h1.nobreak {{ break-before: auto; }}
h2 {{ font-size: 12.5pt; color: #1f3b57; margin: 6mm 0 2mm; border-left: 4px solid #2f6db0; padding-left: 2.5mm; break-after: avoid; }}
h3 {{ font-size: 10.6pt; color: #2f4f6b; margin: 4mm 0 1.5mm; break-after: avoid; }}
p {{ margin: 0 0 2mm; }}
ul, ol {{ margin: 0 0 2.5mm; padding-left: 5.5mm; }} li {{ margin: .4mm 0; }}
code, .mono {{ font-family: "DejaVu Sans Mono", "{F}", monospace; font-size: 8.4pt; background: #f2f5f7; padding: 0 1mm; border-radius: .8mm; color: #234; }}
pre {{ font-family: "DejaVu Sans Mono", "{F}", monospace; font-size: 7.9pt; line-height: 1.45; background: #f6f8fa; border: 1px solid #dde3e7; border-radius: 1.5mm; padding: 2.5mm 3mm; margin: 1mm 0 3mm; white-space: pre-wrap; break-inside: avoid; }}
table {{ border-collapse: collapse; width: 100%; margin: 1mm 0 3.5mm; font-size: 8.5pt; line-height: 1.45; }}
th, td {{ border: 1px solid #d3dbe0; padding: 1mm 1.8mm; text-align: left; vertical-align: top; }}
th {{ background: #eaf0f5; color: #1f3b57; font-weight: 700; }}
tr {{ break-inside: avoid; }}
td.n, th.n {{ text-align: right; white-space: nowrap; }} td.c, th.c {{ text-align: center; white-space: nowrap; }} td.nw {{ white-space: nowrap; }}
.note {{ border: 1px solid #e6c98a; background: #fffaf0; border-radius: 1.5mm; padding: 2mm 3mm; margin: 2mm 0 3mm; font-size: 8.9pt; break-inside: avoid; }}
.warn {{ border: 1px solid #e0a0a0; background: #fff6f6; border-radius: 1.5mm; padding: 2mm 3mm; margin: 2mm 0 3mm; font-size: 8.9pt; break-inside: avoid; }}
.ok {{ border: 1px solid #a9cfb2; background: #f4faf5; border-radius: 1.5mm; padding: 2mm 3mm; margin: 2mm 0 3mm; font-size: 8.9pt; break-inside: avoid; }}
.note b:first-child, .warn b:first-child, .ok b:first-child {{ color: #1f3b57; }}
.fig {{ text-align: center; margin: 2mm 0 1mm; break-inside: avoid; }}
.fig svg {{ max-width: 100%; height: auto; }}
.shot {{ border: 1px solid #c9d3d8; }}
.cap {{ text-align: center; font-size: 8.2pt; color: #5c6e76; margin-bottom: 3.5mm; }}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }}
.tag {{ display: inline-block; font-size: 7.3pt; font-weight: 700; color: #fff; border-radius: .8mm; padding: 0 1.2mm; line-height: 1.6; }}
.t-fe {{ background: #2f6db0; }} .t-be {{ background: #2e7d32; }} .t-ok {{ background: #2e7d32; }} .t-ng {{ background: #c62828; }} .t-gr {{ background: #78909c; }} .t-wa {{ background: #ef6c00; }}
.cover {{ height: 262mm; display: flex; flex-direction: column; justify-content: space-between; }}
.cover .top {{ margin-top: 40mm; }}
.cover .sys {{ font-size: 12pt; color: #5c6e76; letter-spacing: .08em; }}
.cover .h0 {{ display: block; font-size: 26pt; font-weight: 700; color: #1f3b57; margin: 6mm 0 3mm; line-height: 1.3; }}
.cover .sub {{ font-size: 12pt; color: #2f4f6b; }}
.cover .bar {{ height: 3px; background: linear-gradient(90deg, #1f3b57, #2f6db0 60%, transparent); margin: 8mm 0; }}
.cover table {{ width: 140mm; font-size: 9.5pt; }} .cover table th {{ width: 32mm; }}
.toc {{ font-size: 9.6pt; }}
.toc div {{ display: flex; gap: 2mm; padding: .7mm 0; border-bottom: 1px dotted #c9d3d8; }}
.toc .l2 {{ padding-left: 7mm; font-size: 9pt; color: #3d5566; }}
.key {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 2.5mm; margin: 2mm 0 4mm; }}
.key div {{ border: 1px solid #c9d6e2; border-top: 3px solid #2f6db0; border-radius: 1.5mm; padding: 2mm 2.5mm; font-size: 8.8pt; line-height: 1.5; background: #fbfdff; }}
.key b {{ display: block; color: #1f3b57; font-size: 9.6pt; margin-bottom: .6mm; }}
'''

def cover(title, sub, code, rows):
    trs = ''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in rows)
    return f'''<div class="cover"><div class="top"><div class="sys">心カテーテルレポートシステム（cate-report）</div>
<div class="h0">{title}</div><div class="sub">{sub}</div><div class="bar"></div><table>{trs}</table></div>
<div style="font-size:8.5pt;color:#7a8a91">文書番号 {code}　／　作成日 {DATE}　／　ソース：cathreport（frontend/src・backend-node/src）</div></div>'''

def toc(body):
    items = re.findall(r'<h([12])[^>]*id="([^"]+)"[^>]*>(.*?)</h\1>', body)
    out = ''.join(f'<div class="l{lv}">{re.sub("<[^>]+>", "", t)}</div>' for lv, i, t in items)
    return f'<h1 class="nobreak" style="break-before:page">目次</h1><div class="toc">{out}</div>'

def build_a4(name, doctitle, cov, body):
    css = A4CSS.replace('DOCTITLE', doctitle)
    doc = f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>{esc(doctitle)}</title><style>{css}</style></head><body>{cov}{toc(body)}{body}</body></html>'
    hp = OUT / f'{name}.html'; hp.write_text(doc, encoding='utf-8'); pdf = OUT / f'{name}.pdf'; _pdf(hp, pdf); return pdf

# ---------------------------------------------------------------- A3
AC = '#283593'
A3CSS = f'''
@page {{ size: A3 landscape; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; font-family: "{F}", sans-serif; color: #1f2a33; }}
.page {{ width: 420mm; height: 297mm; padding: 10mm 12mm 7mm; display: flex; flex-direction: column; overflow: hidden; }}
.hd {{ display: flex; align-items: flex-end; justify-content: space-between; border-bottom: 2.5px solid {AC}; padding-bottom: 2.2mm; margin-bottom: 3.5mm; }}
.hd h1 {{ margin: 0; font-size: 21pt; color: {AC}; letter-spacing: .03em; }}
.hd h1 small {{ font-size: 11pt; color: #5c6bc0; font-weight: 700; margin-left: 3mm; letter-spacing: 0; }}
.hd .sub {{ font-size: 10.3pt; color: #4a5d66; margin-top: 1mm; }}
.hd .meta {{ text-align: right; font-size: 8.8pt; color: #5c6e76; line-height: 1.5; }}
.ft {{ margin-top: 2mm; font-size: 7.8pt; color: #7a8a91; display: flex; justify-content: space-between; gap: 6mm; }}
.body {{ flex: 1; min-height: 0; }}
.box {{ border: 1.2px solid #c9cfe0; border-radius: 2.5mm; background: #fff; padding: 1.8mm 2.6mm; }}
.box h3 {{ margin: 0 0 1.2mm; font-size: 11.4pt; color: {AC}; }}
.box h4 {{ margin: 1mm 0 .6mm; font-size: 9.6pt; color: #303f9f; }}
.box p, .box li {{ margin: 0; font-size: 8.8pt; line-height: 1.45; }}
.box ul, .box ol {{ margin: .3mm 0 0; padding-left: 4.5mm; }} .box li {{ margin: .2mm 0; }}
.muted {{ color: #5c6e76; font-size: 8pt !important; }}
code {{ font-family: "DejaVu Sans Mono", "{F}", monospace; font-size: 7.8pt; background: #eef0f8; border-radius: .7mm; padding: 0 .8mm; color: #1a237e; }}
pre {{ font-family: "DejaVu Sans Mono", "{F}", monospace; font-size: 7.4pt; line-height: 1.38; background: #f5f6fb; border: 1px solid #d6dae9; border-radius: 1.5mm; padding: 1.5mm 2.2mm; margin: .8mm 0; white-space: pre-wrap; }}
table.t {{ border-collapse: collapse; width: 100%; font-size: 8.3pt; }}
table.t th, table.t td {{ border: 1px solid #d6dae9; padding: .55mm 1.4mm; text-align: left; vertical-align: top; line-height: 1.36; }}
table.t th {{ background: #eceef8; color: #1a237e; }}
td.c {{ text-align: center; }} td.nw {{ white-space: nowrap; }}
.tag {{ display: inline-block; font-size: 7.2pt; font-weight: 700; color: #fff; border-radius: .8mm; padding: 0 1.2mm; line-height: 1.6; vertical-align: 1px; }}
.shot {{ border: 1px solid #c9cfe0; display: block; }}
.wrap {{ display: grid; gap: 3mm; height: 100%; }}
.col {{ display: flex; flex-direction: column; gap: 2.4mm; min-height: 0; }}
.warn {{ border-color: #e6b6b0; background: #fff8f7; }} .warn h3 {{ color: #b3261e !important; }}
.okb {{ border-color: #a9cfb2; background: #f5fbf6; }} .okb h3 {{ color: #2e7d32 !important; }}
.dg svg {{ width: 100%; height: auto; display: block; }}
.yes {{ color: #2e7d32; font-weight: 700; }} .no {{ color: #c62828; font-weight: 700; }}
'''

def a3page(name, title, sub, code, body, foot, extra=''):
    h = f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>{title}</title><style>{A3CSS}{extra}</style></head><body><div class="page">
<div class="hd"><div><h1>{title}<small>― 開発者・アプリ設計者の視点</small></h1><div class="sub">{sub}</div></div>
<div class="meta">心カテーテルレポートシステム（cate-report）<br>{code}　作成日 {DATE}<br>ソース：frontend/src・backend-node/src（2026-12-07 時点）</div></div>
<div class="body">{body}</div><div class="ft"><span>{foot}</span><span>A3 横</span></div></div></body></html>'''
    hp = OUT / f'{name}.html'; hp.write_text(h, encoding='utf-8'); pdf = OUT / f'{name}.pdf'; _pdf(hp, pdf); return pdf

def tbl(head, rows, cls=''):
    h = ''.join(f'<th>{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="t {cls}"><tr>{h}</tr>{b}</table>'

def box(title, body, cls=''): return f'<div class="box {cls}"><h3>{title}</h3>{body}</div>'
def tag(t, c): return f'<span class="tag" style="background:{c}">{t}</span>'
