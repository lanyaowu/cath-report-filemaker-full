"""A3 機能図（10〜13）の共通部品"""
import pathlib
import common
from common import F

common.DATE = '2026-12-03'
PNG = pathlib.Path(__file__).resolve().parent / 'png_func'

H = f'''graph [fontname="{F}", fontsize=11, bgcolor="transparent", nodesep=0.28, ranksep=0.42, newrank=true];
 node [fontname="{F}", fontsize=11, shape=box, style="rounded,filled", fillcolor="#ffffff", color="#7986cb", margin="0.10,0.04"];
 edge [fontname="{F}", fontsize=9.5, color="#5d6b86", fontcolor="#283593", arrowsize=0.6];'''


def img(n, st='width:100%'):
    return f'<img class="shot" src="{(PNG / n).as_uri()}" style="{st}">'


def tbl(head, rows, cls=''):
    h = ''.join(f'<th>{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="t {cls}"><tr>{h}</tr>{b}</table>'


def box(title, body, cls=''):
    return f'<div class="box {cls}"><h3>{title}</h3>{body}</div>'


def tag(t, c):
    return f'<span class="tag" style="background:{c}">{t}</span>'


CSS = '''
.wrap { display: grid; gap: 3.2mm; height: 100%; }
.col { display: flex; flex-direction: column; gap: 2.4mm; min-height: 0; }
.box { padding: 1.8mm 2.6mm; }
.box h3 { font-size: 11.4pt; }
.box p, .box li { font-size: 8.9pt !important; line-height: 1.45 !important; }
table.t { font-size: 8.4pt; }
table.t td, table.t th { padding: .55mm 1.4mm; line-height: 1.36; }
.shot { border: 1px solid #c9cfe0; display: block; margin: .8mm 0; }
.dg svg { width: 100%; height: 100%; display: block; }
.nw td:first-child, td.nw { white-space: nowrap; }
.warn { border-color: #e6b6b0; background: #fff8f7; }
.warn h3 { color: #b3261e !important; }
.muted { color: #5c6e76; font-size: 8pt !important; }
code { font-size: 7.8pt; }
pre.js { font-size: 7.6pt; background: #f6f8fc; border: 1px solid #d6dae9; border-radius: 1.4mm; padding: 1.4mm 2mm; margin: .6mm 0; line-height: 1.35; white-space: pre-wrap; }
.kv2 { display: grid; grid-template-columns: 1fr 1fr; gap: 1.6mm; }
'''


def lanes(actors, steps, cls=''):
    """スイムレーン表。steps: (lane, text) ／ ('note', text) ／ ('alt', text)。lane は actors の添字"""
    h = '<th class="ln">#</th>' + ''.join(f'<th>{a}</th>' for a in actors)
    rows, n = [], 0
    for lane, text in steps:
        if lane == 'note':
            rows.append(f'<tr class="lnote"><td></td><td colspan="{len(actors)}">{text}</td></tr>')
        elif lane == 'alt':
            rows.append(f'<tr class="lalt"><td></td><td colspan="{len(actors)}">{text}</td></tr>')
        else:
            n += 1
            cells = ''.join(f'<td class="on">{text}</td>' if i == lane else '<td class="off"></td>' for i in range(len(actors)))
            rows.append(f'<tr><td class="ln">{n}</td>{cells}</tr>')
    return f'<table class="t lanes {cls}"><tr>{h}</tr>{"".join(rows)}</table>'


LANES_CSS = '''
table.lanes { table-layout: fixed; width: 100%; }
table.lanes th.ln, table.lanes td.ln { width: 4.5mm; text-align: center; color: #5c6e76; }
table.lanes td.off { background: repeating-linear-gradient(90deg, transparent 0 calc(50% - .2mm), #c5cae9 calc(50% - .2mm) calc(50% + .2mm), transparent calc(50% + .2mm)); }
table.lanes td.on { background: #eef1fb; border: 1px solid #9fa8da; }
table.lanes tr.lnote td { background: #fff8e1; color: #5d4300; font-size: 6.9pt; }
table.lanes tr.lalt td { background: #ede7f6; color: #4a148c; font-weight: bold; font-size: 6.9pt; }
'''


LANE_COL = ['#e3f2fd', '#e8eaf6', '#e8f5e9', '#fff3e0', '#fce4ec']


def flow(actors, steps, cls=''):
    """処理の順番の表（# ｜ 担当 ｜ 処理）。steps は lanes と同じ形式"""
    rows, n = [], 0
    for lane, text in steps:
        if lane in ('note', 'alt'):
            rows.append(f'<tr class="l{lane}"><td></td><td colspan="2">{text}</td></tr>')
        else:
            n += 1
            rows.append(f'<tr><td class="ln">{n}</td><td class="who" style="background:{LANE_COL[lane]}">{actors[lane]}</td><td>{text}</td></tr>')
    return f'<table class="t lanes flow {cls}"><tr><th class="ln">#</th><th class="who">担当</th><th>処理</th></tr>{"".join(rows)}</table>'


LANES_CSS += '''
table.flow td.who, table.flow th.who { width: 22mm; white-space: nowrap; font-size: 6.8pt; }
'''
