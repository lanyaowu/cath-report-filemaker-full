from common import page, to_pdf, dot_svg, F
import os, re, collections, pathlib

SRC = pathlib.Path('/mnt/user-data/uploads/cathreport')


def grp(p):
    p = p.replace('frontend/src/', 'F/').replace('backend-node/src/', 'B/')
    parts = p.split('/')
    if parts[0] == 'F':
        if len(parts) == 2:
            return 'F/' + parts[1].split('.')[0]
        if parts[1] in ('components', 'screens') and len(parts) > 3:
            return 'F/' + parts[1] + '/' + parts[2]
        return 'F/' + parts[1]
    return 'B/' + ('routes' if parts[1] == 'routes' else parts[1].split('.')[0])


files, lines = [], collections.Counter()
for base in ['frontend/src', 'backend-node/src']:
    for dp, dn, fn in os.walk(SRC / base):
        for f in fn:
            if f.endswith(('.ts', '.tsx')):
                rel = os.path.relpath(os.path.join(dp, f), SRC)
                files.append(rel)
                lines[grp(rel)] += len(open(SRC / rel, encoding='utf-8').read().split('\n'))
nfiles = collections.Counter(grp(f) for f in files)
edges = collections.Counter()
for f in files:
    t = open(SRC / f, encoding='utf-8').read()
    for m in re.finditer(r"from '(\.[^']+)'", t):
        tgt = os.path.normpath(os.path.join(os.path.dirname(f), m.group(1)))
        cands = [tgt + e for e in ('.ts', '.tsx', '/index.ts', '/index.tsx', '')] + [re.sub(r'\.js$', '.ts', tgt)]
        hit = next((c for c in cands if (SRC / c).is_file()), None)
        if hit and grp(f) != grp(hit):
            edges[(grp(f), grp(hit))] += 1

fanin = collections.Counter()
for (a, b), n in edges.items():
    fanin[b] += 1

LAYER = {  # 色と段
    'F/main': ('起動', '#e8eaf6'), 'F/App': ('起動', '#e8eaf6'),
    'F/screens': ('画面', '#e3f2fd'), 'F/screens/Pci': ('画面', '#e3f2fd'), 'F/screens/CagLvg': ('画面', '#e3f2fd'), 'F/screens/CathRecord': ('画面', '#e3f2fd'),
    'F/screens/Conference': ('画面', '#e3f2fd'), 'F/screens/PressureIvus': ('画面', '#e3f2fd'),
    'F/components/layout': ('部品', '#e0f2f1'), 'F/components/dialogs': ('部品', '#e0f2f1'), 'F/components/auth': ('部品', '#e0f2f1'),
    'F/components/print': ('部品', '#e0f2f1'), 'F/components/common': ('部品', '#e0f2f1'),
    'F/form': ('基盤', '#fff3e0'), 'F/state': ('基盤', '#ffe0b2'), 'F/storage': ('基盤', '#ffe0b2'),
    'F/model': ('ドメイン', '#f3e5f5'), 'F/utils': ('ドメイン', '#f3e5f5'), 'F/constants': ('ドメイン', '#f3e5f5'), 'F/types': ('ドメイン', '#f3e5f5'),
    'F/auth': ('横断', '#eceff1'), 'F/audit': ('横断', '#eceff1'), 'F/i18n': ('横断', '#eceff1'), 'F/config': ('横断', '#eceff1'),
}


def nid(g):
    return g.replace('/', '_')


def lab(g):
    short = g[2:]
    return f'<<B>{short}</B><BR/><FONT POINT-SIZE="8">{nfiles[g]} ファイル・{lines[g]:,} 行</FONT>>'


fe_nodes = [g for g in nfiles if g.startswith('F/')]
be_nodes = [g for g in nfiles if g.startswith('B/')]
ranks = collections.defaultdict(list)
for g in fe_nodes:
    ranks[LAYER.get(g, ('横断', '#eceff1'))[0]].append(g)

dot = [f'''digraph G {{ graph [rankdir=TB, fontname="{F}", bgcolor="transparent", nodesep=0.18, ranksep=1.15, newrank=true, splines=true];
 node [fontname="{F}", fontsize=10, shape=box, style="rounded,filled", color="#7986cb", margin="0.1,0.04"];
 edge [color="#9fa8da", arrowsize=0.55];
 subgraph cluster_fe {{ label=<<B>FrontEnd（frontend/src）</B>>; fontsize=13; style="rounded"; color="#9fa8da";''']
for g in fe_nodes:
    dot.append(f'  {nid(g)} [label={lab(g)}, fillcolor="{LAYER.get(g, ("", "#eceff1"))[1]}"];')
for r in ['起動', '画面', '部品', '基盤', 'ドメイン', '横断']:
    if ranks[r]:
        dot.append('  {rank=same; ' + '; '.join(nid(g) for g in ranks[r]) + ';}')
dot.append(' }')

SPECIAL = {('F/form', 'F/state'), ('F/model', 'F/state'), ('F/screens/CathRecord', 'F/screens/CagLvg'), ('F/components/auth', 'F/components/dialogs')}
for (a, b), n in edges.items():
    if a.startswith('B/'):
        continue
    pw = 0.6 + min(n, 18) * 0.18
    extra = ', color="#e53935", style=dashed, penwidth=1.6, constraint=false' if (a, b) in SPECIAL else f', penwidth={pw:.2f}'
    lbl = f', label="{n}", fontsize=7.5, fontcolor="#5c6bc0"' if n >= 5 else ''
    dot.append(f' {nid(a)} -> {nid(b)} [{extra[2:]}{lbl}];')
for a in ['F_state', 'F_storage', 'F_form']:
    for b in ['F_model', 'F_utils', 'F_constants', 'F_types']:
        dot.append(f' {a} -> {b} [style=invis, weight=3];')
dot.append('}')
GRAPH = dot_svg('\n'.join(dot))
bd = [f'''digraph G {{ graph [rankdir=LR, fontname="{F}", bgcolor="transparent", nodesep=0.06, ranksep=1.3];
 node [fontname="{F}", fontsize=10, shape=box, style="rounded,filled", fillcolor="#e8f5e9", color="#66bb6a", margin="0.08,0.03"];
 edge [color="#81c784", arrowsize=0.55];''']
for g in be_nodes:
    bd.append(f'  {nid(g)} [label={lab(g)}];')
for (a, b), n in edges.items():
    if a.startswith('B/'):
        bd.append(f' {nid(a)} -> {nid(b)};')
bd.append('}')
GRAPH_BE = dot_svg('\n'.join(bd))

top_in = sorted(fanin.items(), key=lambda x: -x[1])[:10]
fan_rows = ''.join(f'<tr><td class="mono">{g[2:]}</td><td class="n">{n}</td><td class="n">{sum(c for (a, b), c in edges.items() if b == g)}</td></tr>' for g, n in top_in)

CSS = '''
.g { height: 100%; display: grid; grid-template-columns: 1fr 100mm; gap: 4mm; }
.right { display: flex; flex-direction: column; gap: 2.6mm; }
.lg { display: flex; flex-wrap: wrap; gap: 1mm 3mm; font-size: 8pt; margin-top: 1mm; }
.lg i { display: inline-block; width: 6mm; height: 3.5mm; border-radius: .8mm; border: 1px solid #9fa8da; vertical-align: -1px; margin-right: 1mm; }
'''

body = f'''<div class="g">
<div class="panel"><h2>A．モジュール（ディレクトリ）間の import 依存（ソースから自動集計）</h2><div class="fig" style="flex:3">{GRAPH}</div>
  <div style="display:flex;gap:3mm;align-items:center;border-top:1px dashed #c9cfe0;padding-top:1mm;height:38mm"><div style="font-weight:700;color:#2e7d32;font-size:10.5pt;white-space:nowrap">BackEnd<br><span style="font-size:8pt;font-weight:400">backend-node/src</span></div><div class="fig" style="flex:1;height:100%">{GRAPH_BE}</div></div>
  <div class="lg"><span><i style="background:#e8eaf6"></i>起動</span><span><i style="background:#e3f2fd"></i>画面</span><span><i style="background:#e0f2f1"></i>部品</span>
  <span><i style="background:#ffe0b2"></i>状態・保存</span><span><i style="background:#fff3e0"></i>フォーム基盤</span><span><i style="background:#f3e5f5"></i>ドメイン（型・既定値・計算）</span><span><i style="background:#eceff1"></i>横断</span>
  <span><i style="background:#e8f5e9;border-color:#66bb6a"></i>BackEnd</span><span>矢印の太さ・数字＝import の数（5 以上を表示）／<b style="color:#e53935">赤の点線</b>＝層の向きの例外</span></div></div>
<div class="right">
  <div class="box"><h3>B．層の決まり</h3><ol>
    <li>画面 → 部品 → フォーム基盤 → 状態・保存 → ドメインの向きに依存する（逆向きは作らない）</li>
    <li>ドメイン（types・model・utils・constants）は React に依存しない → 単体テストの対象</li>
    <li>保存先は <code>storage/StorageAdapter</code> のインターフェースだけに依存（Local／Remote を差し替え可能）</li>
    <li>BackEnd は routes → rules・options → security の順。security.ts は依存なし</li></ol></div>
  <div class="box"><h3>C．多く参照されるモジュール（変更の影響が大きい）</h3>
    <table class="t"><tr><th>モジュール</th><th>参照元の数</th><th>import の数</th></tr>{fan_rows}</table>
    <p class="muted" style="margin-top:1mm;font-size:8pt">参照元の数＝そこを import しているモジュール（ディレクトリ）の数。</p></div>
  <div class="box"><h3>D．層の向きの例外（赤の点線）</h3><ul>
    <li><code>form/repeat.tsx</code> → <code>state/AppContext</code>（DelRowBtn が削除の確認ダイアログ app.confirm を使う）、<code>form/FormContext</code> → <code>state/screens</code>（型のみ）</li>
    <li><code>model/ownership.ts</code> → <code>state/screens</code>（ScreenKey の型のみ）</li>
    <li><code>screens/CathRecord</code> → <code>screens/CagLvg</code>（PastCopy を共用）</li>
    <li><code>components/auth</code> → <code>components/dialogs</code>（保存先の設定ダイアログ）</li></ul>
    <p class="muted" style="font-size:8pt;margin-top:.8mm">ファイル単位の循環 import は無い（state/AppContext → form/OptionsContext、form/repeat → state/AppContext は別ファイル）。</p></div>
  <div class="box"><h3>E．拡張点</h3><ul>
    <li>保存先を増やす：<code>StorageAdapter</code> を実装し <code>createAdapter</code> に追加</li>
    <li>入力部品を増やす：<code>useField(path)</code> を使えば変更判定・参照表示・確定ロックが働く</li>
    <li>API を増やす：<code>api</code> ルーターに追加し、<code>allow</code>／<code>requirePermission</code> と <code>audit()</code> を必ず通す</li></ul></div>
</div></div>'''

html = page('アプリの構成図（FrontEnd・BackEnd）', 'ディレクトリ単位のモジュール構成と import の依存関係、層の決まりと例外、変更の影響範囲', 'DV-AR', body,
            'import の集計はソースの相対 import（from \'./…\'）を対象にした自動集計（外部パッケージ・JSON の import は除く）。行数・ファイル数も同時点。', CSS)
print(to_pdf('03_アプリ構成図_開発者', html))
