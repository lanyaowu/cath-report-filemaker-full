"""開発者・アプリ設計者の視点の A3 図：共通の部品"""
import pathlib, subprocess, json, tempfile

OUT = pathlib.Path(__file__).parent / 'out'
OUT.mkdir(exist_ok=True)
DATE = '2026-12-02'
F = 'Noto Sans CJK JP'
C = '#283593'  # 主色（藍）

CSS = f'''
@page {{ size: A3 landscape; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; font-family: "{F}", sans-serif; color: #1f2a33; }}
.page {{ width: 420mm; height: 297mm; padding: 10mm 12mm 7mm; display: flex; flex-direction: column; overflow: hidden; }}
.hd {{ display: flex; align-items: flex-end; justify-content: space-between; border-bottom: 2.5px solid {C}; padding-bottom: 2.2mm; margin-bottom: 4mm; }}
.hd h1 {{ margin: 0; font-size: 21pt; color: {C}; letter-spacing: .03em; }}
.hd h1 small {{ font-size: 11pt; color: #5c6bc0; font-weight: 700; margin-left: 3mm; letter-spacing: 0; }}
.hd .sub {{ font-size: 10.3pt; color: #4a5d66; margin-top: 1mm; }}
.hd .meta {{ text-align: right; font-size: 8.8pt; color: #5c6e76; line-height: 1.5; }}
.ft {{ margin-top: 2mm; font-size: 7.8pt; color: #7a8a91; display: flex; justify-content: space-between; gap: 6mm; }}
.body {{ flex: 1; min-height: 0; }}
.box {{ border: 1.2px solid #c9cfe0; border-radius: 2.5mm; background: #fff; padding: 2.4mm 3mm; }}
.box h3 {{ margin: 0 0 1.2mm; font-size: 11pt; color: {C}; }}
.box h4 {{ margin: 0 0 .8mm; font-size: 9.8pt; color: #303f9f; }}
.box p, .box li {{ margin: 0; font-size: 8.8pt; line-height: 1.5; }}
.box ul, .box ol {{ margin: .3mm 0 0; padding-left: 4.5mm; }}
.box li {{ margin: .25mm 0; }}
.muted {{ color: #5c6e76; }}
code, .mono {{ font-family: "DejaVu Sans Mono", "{F}", monospace; font-size: .9em; background: #eef0f8; border-radius: .7mm; padding: 0 .8mm; color: #1a237e; }}
pre {{ font-family: "DejaVu Sans Mono", "{F}", monospace; font-size: 7.6pt; line-height: 1.42; background: #f5f6fb; border: 1px solid #d6dae9; border-radius: 1.5mm; padding: 1.8mm 2.4mm; margin: 1mm 0; white-space: pre-wrap; }}
table.t {{ border-collapse: collapse; width: 100%; font-size: 8.2pt; }}
table.t th, table.t td {{ border: 1px solid #d6dae9; padding: .6mm 1.5mm; text-align: left; vertical-align: top; line-height: 1.38; }}
table.t th {{ background: #eceef8; color: #1a237e; }}
td.n {{ text-align: right; white-space: nowrap; }} td.c {{ text-align: center; }}
.tag {{ display: inline-block; font-size: 7.2pt; font-weight: 700; color: #fff; border-radius: .8mm; padding: 0 1.2mm; line-height: 1.6; vertical-align: 1px; }}
.fig {{ position: relative; min-height: 0; }}
.fig svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.panel {{ border: 1.2px solid #c9cfe0; border-radius: 2.5mm; padding: 2mm 3mm; display: flex; flex-direction: column; min-height: 0; background: #fff; }}
.panel > h2 {{ margin: 0 0 1mm; font-size: 11.5pt; color: {C}; }}
.panel > .fig {{ flex: 1; }}
'''


def page(title, sub, code, body, foot, extra_css=''):
    return f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>{title}</title>
<style>{CSS}{extra_css}</style></head><body><div class="page">
<div class="hd"><div><h1>{title}<small>― 開発者・アプリ設計者の視点</small></h1><div class="sub">{sub}</div></div>
<div class="meta">心カテーテルレポートシステム（cate-report）<br>{code}　作成日 {DATE}<br>ソース：frontend/src・backend-node/src（2026-12-02 時点）</div></div>
<div class="body">{body}</div>
<div class="ft"><span>{foot}</span><span>A3 横</span></div>
</div></body></html>'''


def to_pdf(name, html_text):
    hp = OUT / f'{name}.html'
    hp.write_text(html_text, encoding='utf-8')
    pdf = OUT / f'{name}.pdf'
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                    f'--print-to-pdf={pdf}', hp.as_uri()], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    return pdf


def dot_svg(dot):
    r = subprocess.run(['dot', '-Tsvg'], input=dot.encode('utf-8'), capture_output=True, check=True)
    s = r.stdout.decode('utf-8')
    return s[s.index('<svg'):]


def mmd_svg(src, name):
    d = OUT / 'mmd'
    d.mkdir(exist_ok=True)
    (d / f'{name}.mmd').write_text(src, encoding='utf-8')
    cfg = d / 'cfg.json'
    cfg.write_text(json.dumps({'theme': 'neutral', 'fontFamily': F, 'themeVariables': {'noteBkgColor': '#fff8e1', 'noteTextColor': '#3a3a3a', 'noteBorderColor': '#d8b46a', 'fontFamily': F}, 'sequence': {'actorFontFamily': F, 'messageFontFamily': F, 'noteFontFamily': F,
                                                                          'mirrorActors': False, 'wrap': True, 'messageFontSize': 13, 'noteFontSize': 12, 'actorFontSize': 14}}), encoding='utf-8')
    pp = d / 'pp.json'
    pp.write_text(json.dumps({'args': ['--no-sandbox']}), encoding='utf-8')
    subprocess.run(['mmdc', '-i', str(d / f'{name}.mmd'), '-o', str(d / f'{name}.svg'), '-c', str(cfg), '-p', str(pp), '-b', 'transparent'],
                   check=True, capture_output=True)
    s = (d / f'{name}.svg').read_text(encoding='utf-8')
    return s[s.index('<svg'):]
