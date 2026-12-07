"""医療現場の視点の A3 図：共通の部品（CSS・ページ枠・PDF 出力）"""
import pathlib, subprocess

OUT = pathlib.Path(__file__).parent / 'out'
OUT.mkdir(exist_ok=True)
DATE = '2026-12-01'

CSS = '''
@page { size: A3 landscape; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; font-family: "Noto Sans CJK JP", sans-serif; color: #22343c; }
.page { width: 420mm; height: 297mm; padding: 10mm 12mm 7mm; display: flex; flex-direction: column; overflow: hidden; }
.hd { display: flex; align-items: flex-end; justify-content: space-between; border-bottom: 2.5px solid #7a2e3a; padding-bottom: 2.2mm; margin-bottom: 4mm; }
.hd h1 { margin: 0; font-size: 21pt; color: #7a2e3a; letter-spacing: .04em; }
.hd h1 small { font-size: 11pt; color: #9a5a64; font-weight: 700; margin-left: 3mm; letter-spacing: 0; }
.hd .sub { font-size: 10.3pt; color: #4a5d66; margin-top: 1mm; }
.hd .meta { text-align: right; font-size: 8.8pt; color: #5c6e76; line-height: 1.5; }
.ft { margin-top: 2mm; font-size: 7.8pt; color: #7a8a91; display: flex; justify-content: space-between; gap: 6mm; }
.body { flex: 1; min-height: 0; }
.box { border: 1.3px solid #c5d1d6; border-radius: 2.5mm; background: #fff; padding: 2.4mm 3mm; }
.box h3 { margin: 0 0 1.2mm; font-size: 10.8pt; color: #1f3b57; }
.box h4 { margin: 0 0 .8mm; font-size: 9.6pt; color: #1f3b57; }
.box p, .box li { margin: 0; font-size: 8.4pt; line-height: 1.48; }
.box ul { margin: .3mm 0 0; padding-left: 4.3mm; }
.box li { margin: .2mm 0; }
.muted { color: #5c6e76; }
.small { font-size: 7.8pt !important; }
.tag { display: inline-block; font-size: 7pt; font-weight: 700; color: #fff; border-radius: .8mm; padding: 0 1.1mm; line-height: 1.6; vertical-align: 1px; }
.man { background: #b45f06; } .auto { background: #2e7d32; } .img { background: #6a4c93; } .ref { background: #2f6db0; } .copy { background: #00838f; } .warn { background: #c62828; } .none { background: #90a4ae; }
.dr { background: #1565c0; } .sec { background: #00897b; } .adm { background: #6d4c41; } .sys { background: #546e7a; } .vw { background: #9e9e9e; }
.arrow { display: flex; align-items: center; justify-content: center; color: #8a9aa1; font-size: 20pt; }
table.t { border-collapse: collapse; width: 100%; font-size: 8pt; }
table.t th, table.t td { border: 1px solid #d5dde0; padding: .6mm 1.5mm; text-align: left; vertical-align: top; line-height: 1.38; }
table.t th { background: #f3eef0; color: #5a2a33; }
.legend { display: flex; flex-wrap: wrap; gap: 1mm 3.5mm; font-size: 8pt; align-items: center; }
'''


def page(title, sub, code, body, foot, extra_css=''):
    return f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>{title}</title>
<style>{CSS}{extra_css}</style></head><body><div class="page">
<div class="hd"><div><h1>{title}<small>― 医療現場の視点</small></h1><div class="sub">{sub}</div></div>
<div class="meta">心カテーテルレポートシステム（cate-report）<br>{code}　作成日 {DATE}<br>ソース：cathreport（frontend/src・backend-node/src・README）</div></div>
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
