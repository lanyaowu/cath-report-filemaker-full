"""開発資料（A4 縦）の共通部品：CSS・表紙・目次・図・PDF 出力"""
import html, pathlib, re, subprocess

SRC = pathlib.Path('/mnt/user-data/uploads/cathreport')
OUT = pathlib.Path(__file__).parent / 'out'
OUT.mkdir(exist_ok=True)
DATE = '2026-12-02'
F = 'Noto Sans CJK JP'

CSS = f'''
@page {{ size: A4 portrait; margin: 16mm 15mm 16mm 15mm;
  @bottom-center {{ content: counter(page) " / " counter(pages); font: 8pt "{F}"; color: #7a8a91; }}
  @top-right {{ content: string(doctitle); font: 7.5pt "{F}"; color: #9aa6ab; }} }}
@page :first {{ @bottom-center {{ content: none; }} @top-right {{ content: none; }} }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; font-family: "{F}", sans-serif; color: #23323a; font-size: 9.6pt; line-height: 1.62; }}
.doctitle {{ string-set: doctitle content(); display: none; }}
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
td.n, th.n {{ text-align: right; white-space: nowrap; }}
td.c, th.c {{ text-align: center; white-space: nowrap; }}
td.nw {{ white-space: nowrap; }}
.note {{ border: 1px solid #e6c98a; background: #fffaf0; border-radius: 1.5mm; padding: 2mm 3mm; margin: 2mm 0 3mm; font-size: 8.9pt; break-inside: avoid; }}
.warn {{ border: 1px solid #e0a0a0; background: #fff6f6; border-radius: 1.5mm; padding: 2mm 3mm; margin: 2mm 0 3mm; font-size: 8.9pt; break-inside: avoid; }}
.ok {{ border: 1px solid #a9cfb2; background: #f4faf5; border-radius: 1.5mm; padding: 2mm 3mm; margin: 2mm 0 3mm; font-size: 8.9pt; break-inside: avoid; }}
.fig {{ text-align: center; margin: 2mm 0 1mm; break-inside: avoid; }}
.fig svg {{ max-width: 100%; height: auto; }}
.cap {{ text-align: center; font-size: 8.2pt; color: #5c6e76; margin-bottom: 3.5mm; }}
.kv {{ display: grid; grid-template-columns: 34mm 1fr; gap: .8mm 3mm; font-size: 9pt; margin-bottom: 3mm; }}
.kv b {{ color: #1f3b57; }}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }}
.tag {{ display: inline-block; font-size: 7.3pt; font-weight: 700; color: #fff; border-radius: .8mm; padding: 0 1.2mm; line-height: 1.6; }}
.t-fe {{ background: #2f6db0; }} .t-be {{ background: #2e7d32; }} .t-ok {{ background: #2e7d32; }} .t-ng {{ background: #c62828; }} .t-gr {{ background: #78909c; }}
/* 表紙 */
.cover {{ height: 262mm; display: flex; flex-direction: column; justify-content: space-between; }}
.cover .top {{ margin-top: 40mm; }}
.cover .sys {{ font-size: 12pt; color: #5c6e76; letter-spacing: .08em; }}
.cover h0 {{ display: block; font-size: 27pt; font-weight: 700; color: #1f3b57; margin: 6mm 0 3mm; line-height: 1.3; }}
.cover .sub {{ font-size: 12pt; color: #2f4f6b; }}
.cover .bar {{ height: 3px; background: linear-gradient(90deg, #1f3b57, #2f6db0 60%, transparent); margin: 8mm 0; }}
.cover table {{ width: 120mm; font-size: 9.5pt; }}
.cover table th {{ width: 32mm; }}
.toc {{ font-size: 9.6pt; }}
.toc div {{ display: flex; gap: 2mm; padding: .7mm 0; border-bottom: 1px dotted #c9d3d8; }}
.toc .l2 {{ padding-left: 7mm; font-size: 9pt; color: #3d5566; }}
'''


def esc(s):
    return html.escape(str(s), quote=False)


def table(head, rows, cls=None, widths=None):
    cls = cls or [''] * len(head)
    cg = ''
    if widths:
        cg = '<colgroup>' + ''.join(f'<col style="width:{w}">' if w else '<col>' for w in widths) + '</colgroup>'
    h = ''.join(f'<th class="{c}">{x}</th>' for x, c in zip(head, cls))
    b = ''.join('<tr>' + ''.join(f'<td class="{c}">{x}</td>' for x, c in zip(r, cls)) + '</tr>' for r in rows)
    return f'<table>{cg}<tr>{h}</tr>{b}</table>'


def dot_svg(dot):
    r = subprocess.run(['dot', '-Tsvg'], input=dot.encode('utf-8'), capture_output=True, check=True)
    s = r.stdout.decode('utf-8')
    return s[s.index('<svg'):]


def fig(svg, cap, width=None):
    st = f' style="width:{width};margin:0 auto"' if width else ''
    return f'<div class="fig"><div{st}>{svg}</div></div><div class="cap">{cap}</div>'


def cover(title, sub, code, rows):
    trs = ''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in rows)
    return f'''<div class="cover"><div class="top"><div class="sys">心カテーテルレポートシステム（cate-report）</div>
<h0>{title}</h0><div class="sub">{sub}</div><div class="bar"></div>
<table>{trs}</table></div>
<div style="font-size:8.5pt;color:#7a8a91">文書番号 {code}　／　作成日 {DATE}　／　ソース：cathreport（frontend・backend-node）</div></div>'''


def toc(body_html):
    items = re.findall(r'<h([12])[^>]*id="([^"]+)"[^>]*>(.*?)</h\1>', body_html)
    out = ''.join(f'<div class="l{lv}"><a href="#{i}" style="color:inherit;text-decoration:none">{re.sub("<[^>]+>", "", t)}</a></div>' for lv, i, t in items)
    return f'<h1 class="nobreak" style="break-before:page">目次</h1><div class="toc">{out}</div>'


def build(name, doctitle, cover_html, body_html):
    doc = f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>{esc(doctitle)}</title><style>{CSS}</style></head>
<body><div class="doctitle">{esc(doctitle)}</div>{cover_html}{toc(body_html)}{body_html}</body></html>'''
    hp = OUT / f'{name}.html'
    hp.write_text(doc, encoding='utf-8')
    pdf = OUT / f'{name}.pdf'
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                    f'--print-to-pdf={pdf}', hp.as_uri()], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    return pdf


def lines(rel):
    p = SRC / rel
    return len(p.read_text(encoding='utf-8').split('\n')) if p.exists() else None
