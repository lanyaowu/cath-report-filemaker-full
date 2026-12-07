"""DV-FS FrontEnd のステータス 概要（仕組み・機能・グローバル状態・画面切替時の引き継ぎ）A3 横 1 枚"""
import common
from common import page, to_pdf, dot_svg
from fx import H, tbl, box, CSS

common.DATE = '2026-12-04'
C = lambda s: f'<code>{s}</code>'

# ① 仕組み（層の図）
def L(cls, title, items, sub=''):
    its = ''.join(f'<span class="it">{x}</span>' for x in items)
    return f'<div class="ly {cls}"><div class="lt">{title}<small>{sub}</small></div><div class="li">{its}</div></div>'
AR = '<div class="arch">' + \
    L('l-ui', '画面（部品）', ['TopBar', 'SideNav', 'Main：screen で画面を選ぶ', 'ダイアログ', '画面内の状態（タブ等）<br><small>useState・画面を移ると初期</small>'], '　表示と操作') + \
    '<div class="ar2"><span>▼ useApp・useForm・useField で<b>読む</b></span><span>▲ goto・save・form.set などで<b>変える</b></span></div>' + \
    L('l-form', 'フォーム層', ['FormProvider（app.form）', 'Scope（パスの基点）', 'useField（値・変更・参照・読取専用）', 'OptionsProvider（選択値）'], '　入力欄と draft をパスで結ぶ') + \
    '<div class="ar1">▲▼</div>' + \
    '<div class="ly l-ctx"><div class="lt">AppContext ＝ グローバル状態<small>　アプリに 1 つ・21 件</small></div><div class="li g5">' + \
    ''.join(f'<span class="it" style="background:{c}"><b>{t}</b><br>{d}</span>' for t, d, c in [
        ('認証', 'user・token・can', '#eceff1'), ('データ', '患者・レポート<br>マスタ・選択値', '#e8f5e9'),
        ('編集', 'draft・original<br>isNew・highlight', '#fff8e1'), ('画面', 'screen・pending<br>filter', '#e3f2fd'), ('表示', '確認・トースト<br>印刷', '#fce4ec')]) + \
    '</div></div>' + \
    '<div class="ar3"><span>▲▼ 読込・保存</span><span>▲▼ ログイン・設定</span><span>▲▼ 言語</span></div>' + \
    '<div class="g3">' + L('l-ad', 'StorageAdapter', ['Remote → サーバー（MongoDB）', 'Local → localStorage'], '') + \
    L('l-br', 'ブラウザに保存', ['sessionStorage：ログイン', 'localStorage：保存先・言語'], '') + \
    L('l-i18n', 'i18n モジュール', ['表示言語（Context 外）', 'DOM の文字を置き換え'], '') + '</div></div>'

# ② 機能マップ（中心＋8 つ）
FN = [
    ('認証・権限', ['ログイン（Local 8 時間／Remote トークン）', '401 → ログイン画面（draft は残す）', 'can(権限) でボタン・入力を制御']),
    ('データの読込', ['refresh：患者・レポート・マスタ・選択値', '保存先 Local／Remote を切替', '保存・削除のたびに全件を取り直す']),
    ('編集セッション', ['開く・新規 → draft と original', '入力は form.set／setMany', '全画面が 1 つの draft を共有']),
    ('未保存と移動の確認', ['isDirty → 保存ボタンが赤', 'guard → 「取消」「キャンセル」', 'キャンセル → 変更欄を黄色']),
    ('保存・確定・照合', ['必須 → 患者 → レポートの順', '成功で original を更新・再読込', '確定・照合は保存して残る']),
    ('入力欄の状態', ['変更（黄）・参照のみ（青）', '必須未入力・異常値', '確定中・閲覧のみは読取専用']),
    ('画面の切替', ['goto・前後のレコード・開く', '画面内のタブ等は初期に戻る', 'スクロール位置は残る']),
    ('表示・言語', ['確認ダイアログ・トースト・印刷', 'ja／en／zh-CN（cath.lang）', '一覧の絞り込み（filter）']),
]
def fcard(t, xs):
    return f'<div class="fc"><div class="ft">{t}</div><ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul></div>'
cells = [fcard(*f) for f in FN]
FUNC = '<div class="fmap">' + ''.join(cells[:4]) + '<div class="froot">FrontEnd の<br>ステータス管理<small>AppContext ＋ フォーム層</small></div>' + ''.join(cells[4:]) + '</div>'

# 置き場所の数（棒グラフ）
BARS = [('AppContext の useState・useRef', 21, '#5c6bc0'), ('画面・ダイアログ内の useState', 42, '#90a4ae'),
        ('localStorage のキー', 8, '#26a69a'), ('sessionStorage のキー', 2, '#8d6e63'), ('i18n の変数（言語）', 1, '#ab47bc')]
mx = max(b[1] for b in BARS)
bars = '<div class="bars">' + ''.join(
    f'<div class="br"><span class="bl">{n}</span><span class="bb"><i style="width:{v / mx * 100:.0f}%;background:{c}"></i></span><span class="bv">{v}</span></div>'
    for n, v, c in BARS) + '</div>'

# 置き場所ごとの寿命（ガント風）
LIFE = [('画面内の useState', 'その画面を表示している間', 1, '#90a4ae'), ('DOM（スクロール位置）', 'main がある間（ログイン画面で消える）', 2, '#bcaaa4'),
        ('AppContext（メモリ）', 'ページを開いている間（F5 で消える）', 3, '#5c6bc0'), ('sessionStorage', 'タブを閉じるまで（F5 では残る）', 4, '#8d6e63'),
        ('localStorage', 'この端末・ブラウザに残る', 5, '#26a69a'), ('サーバー（MongoDB）', 'ずっと（全端末で共有）', 6, '#2e7d32')]
life = '<div class="life">' + ''.join(
    f'<div class="lr"><span class="ln2">{n}</span><span class="lbar"><i style="width:{v / 6 * 100:.0f}%;background:{c}"></i><em>{d}</em></span></div>' for n, d, v, c in LIFE) + '</div>'

# ③ 寿命のヒートマップ
EV = ['画面を移る（変更なし）', '前後のレコード（変更なし）', '保存成功', '移動確認で取消', '同 キャンセル', 'ログアウト', 'ログイン切れ', '保存先の変更', 'F5 再読込', 'タブを閉じる']
K = {'o': ('残る', '#c8e6c9'), 'n': ('新しく', '#bbdefb'), 'x': ('消える', '#ffcdd2'), 'b': ('戻る', '#ffe0b2'), 'y': ('点く', '#fff59d'), '-': ('―', '#f5f5f5')}
ROWS = [
    ('ログイン（user・token）', 'oooooxxnox'),
    ('患者・レポート一覧', 'oonooxonnx'),
    ('マスタ・選択値', 'oonoooonnx'),
    ('編集中のデータ draft', 'onnbo' + 'xoxxx'),
    ('未保存の変更', '--xxo' + 'xoxxx'),
    ('変更欄の黄色 highlight', 'oxxxy' + 'xoxxx'),
    ('今の画面 screen', 'noono' + 'nonnx'),
    ('一覧の絞り込み filter', 'ooooo' + 'oooxx'),
    ('画面内のタブなど', 'xooxo' + 'xxxxx'),
    ('スクロール位置', 'ooooo' + 'xxxxx'),
    ('保存先・言語の設定', 'ooooo' + 'oonoo'),
    ('Local 版のデータ', 'oonoo' + 'oonoo'),
]
hm = '<table class="t hm"><tr><th>状態 ＼ きっかけ</th>' + ''.join(f'<th class="ev">{e}</th>' for e in EV) + '</tr>' + ''.join(
    f'<tr><td class="rn">{n}</td>' + ''.join(f'<td style="background:{K[c][1]}">{K[c][0]}</td>' for c in v) + '</tr>' for n, v in ROWS) + '</table>'
assert all(len(v) == len(EV) for _, v in ROWS), [len(v) for _, v in ROWS]
leg = ' '.join(f'<span class="lg" style="background:{c}">{t}</span>' for k, (t, c) in K.items() if k != '-')

# ④ 画面切替の流れ
SW = dot_svg(f'''digraph G {{ {H} rankdir=LR; ranksep=0.16; nodesep=0.12; node [fontsize=13]; edge [fontsize=11.5];
 S [label="別の画面を選ぶ\\ngoto(画面)", fillcolor="#e3f2fd", color="#1565c0"];
 Q1 [label="未保存の\\n変更？", shape=diamond, fillcolor="#f5f5f5"];
 MD [label="移動の確認", fillcolor="#ede7f6", color="#6a1b9a"];
 CX [label="キャンセル\\n移動しない・変更欄を黄色", fillcolor="#fff59d", color="#c9a400"];
 DS [label="取消\\ndraft ← original", fillcolor="#ffe0b2", color="#ef6c00"];
 SC [label="setScreen\\n画面を描画", fillcolor="#e8eaf6", color="#3949ab"];
 S -> Q1; Q1 -> SC [label="なし"]; Q1 -> MD [label="あり"];
 MD -> DS; MD -> CX; DS -> SC;
}}''')
SWR = '<div class="g3 res">' + ''.join(f'<div class="rc" style="background:{c};border-color:{b}"><b>{t}</b><br>{d}</div>' for t, d, c, b in [
    ('引き継ぐ', 'AppContext の全部：同じ draft・一覧・絞り込み・ログイン・設定', '#e8f5e9', '#2e7d32'),
    ('作り直す', '前の画面の部品は破棄。新しい画面のタブ・ダイアログは初期値', '#ffebee', '#c62828'),
    ('そのまま残る', 'main のスクロール位置（先頭に戻さない。短い画面では下端）', '#fff8e1', '#c9a400')]) + '</div>'

OPEN = tbl(['操作', '移る画面', '画面の部品'], [
    ['一覧・集計から「開く」', 'カテ記録', '作り直す'],
    ['記録の画面で 前／次のレコード', '<b>今の画面のまま</b>', '<b>残す</b>（タブもそのまま）'],
    ['新規作成（患者を選ぶ／選ばない）', 'カテ記録 ／ 患者情報入力', '作り直す'],
    ['一覧・集計へ（変更なし）', '一覧・集計', 'draft は残り、記録の画面へ戻れる'],
    ['ログアウト・保存先変更・削除', '一覧', 'draft を消す'],
    ['ログイン切れ（401）', 'ログイン画面 → 元の画面', '画面全体を作り直す（draft は残る）'],
], 'nw')

# 状態の推移チャート
STEPS = ['一覧', '開く', '入力', 'PCI へ', 'キャンセル', '保存', 'PCI へ', 'Device タブ', '次のレコード', 'CAG へ', 'PCI へ']
TL = [
    ('screen', ['一覧', 'カテ記録', 'カテ記録', '（確認）', 'カテ記録', 'カテ記録', 'PCI', 'PCI', 'PCI', 'CAG/LVG', 'PCI']),
    ('draft', ['なし', 'A を読込', 'A ＋ 変更', 'A ＋ 変更', 'A ＋ 変更', 'A（保存済）', 'A', 'A', 'B を読込', 'B', 'B']),
    ('isDirty', ['―', 'false', 'true', 'true', 'true', 'false', 'false', 'false', 'false', 'false', 'false']),
    ('highlight', ['false', 'false', 'false', 'false', 'true', 'false', 'false', 'false', 'false', 'false', 'false']),
    ('PCI のタブ', ['―', '―', '―', '―', '―', '―', '基本', 'Device', 'Device', '―', '基本']),
]
def cell(r, v):
    c = '#fff'
    if v in ('true',) and r == 'isDirty': c = '#ffcdd2'
    if v == 'true' and r == 'highlight': c = '#fff59d'
    if v in ('（確認）',): c = '#ede7f6'
    if r == 'PCI のタブ' and v == 'Device': c = '#bbdefb'
    return f'<td style="background:{c}">{v}</td>'
tl = '<table class="t tl"><tr><th></th>' + ''.join(f'<th>{i + 1}<br>{s}</th>' for i, s in enumerate(STEPS)) + '</tr>' + ''.join(
    f'<tr><td class="rn">{r}</td>' + ''.join(cell(r, v) for v in vs) + '</tr>' for r, vs in TL) + '</table>'

col1 = box('① 仕組み：状態はどこにあり、誰が読み書きするか', AR +
           '<p class="muted">状態の中心は AppContext（React Context 1 つ）。入力欄は Scope のパスで draft を読み書きする。サーバーとの通信は StorageAdapter だけが行う</p>') + \
    box('状態の置き場所と数', bars + '<p class="muted">画面内の useState は画面を移ると消える。グローバル状態は AppContext の 21 件</p>') + box('置き場所ごとの寿命（右へ行くほど長く残る）', life)
col2 = box('② 機能：ステータス管理が受け持つこと', FUNC) + \
    box('④ 画面切替時の状態の引き継ぎ', f'<div class="dg" style="height:50mm">{SW}</div>' + SWR)
col3 = box('③ グローバル状態の寿命：何をすると残る・消えるか', hm + f'<p class="muted">{leg}　「移動確認で取消」は未保存の変更を捨てて移る場合。「保存先の変更」の新しく＝ログインを確かめ直す。「ログイン切れ」はログイン画面に替わり、画面の部品が全部作り直される</p>') + \
    box('レコードの開き方と移る画面', OPEN) + \
    box('例：操作に沿った状態の推移', tl + '<p class="muted">3→4：変更があるので移動の確認。5：キャンセルで黄色。8→9：同じ画面のまま次のレコードへ移るとタブは残る。10→11：画面を移るとタブは初期値に戻る</p>') + \
    box('要点', '''<ul>
<li><b>画面を移っても draft は同じ</b>：全画面が 1 つの draft を共有。ただし未保存の変更があると移動の確認が出るため、変更を持ったまま別の画面へは移れない（保存してから移る）</li>
<li><b>画面の部品は作り直す</b>：タブ・ダイアログは初期値に戻る。URL にも残らない。前後のレコードの移動だけは部品を残す</li>
<li><b>スクロール位置は戻さない</b>：main のスクロールは前の画面の位置のまま（新しい画面が短ければ下端）</li></ul>''', 'warn')

body = f'<div class="wrap" style="grid-template-columns:128mm 128mm 1fr"><div class="col">{col1}</div><div class="col">{col2}</div><div class="col">{col3}</div></div>'
X = '''
.box p, .box li { font-size: 7.9pt !important; line-height: 1.36 !important; } table.t { font-size: 7.3pt; } table.t td, table.t th { padding: .3mm 1mm; line-height: 1.26; }
code { font-size: 6.9pt; } .box h3 { font-size: 10.6pt; }
table.hm { table-layout: fixed; width: 100%; } table.hm td, table.hm th { text-align: center; font-size: 6.9pt; padding: .45mm .3mm; }
table.hm th.ev { font-size: 6.5pt; line-height: 1.15; } table.hm td.rn, table.tl td.rn { text-align: left; background: #f5f7fa; font-weight: 600; } table.hm tr th:first-child { width: 27mm; }
table.tl { table-layout: fixed; width: 100%; } table.tl td, table.tl th { text-align: center; font-size: 6.5pt; padding: .4mm .2mm; line-height: 1.2; } table.tl tr th:first-child { width: 14mm; }
.lg { display: inline-block; padding: 0 1.5mm; border-radius: .8mm; font-size: 6.8pt; margin-right: .5mm; color: #333; }
.bars { margin: 1mm 0; } .br { display: grid; grid-template-columns: 46mm 1fr 8mm; align-items: center; gap: 1.5mm; margin: .7mm 0; font-size: 7.6pt; }
.bb { background: #eceff1; height: 3.6mm; border-radius: .6mm; overflow: hidden; } .bb i { display: block; height: 100%; } .bv { font-weight: 700; text-align: right; }
.arch { font-size: 7.6pt; } .ly { border: 1.2px solid #90a4ae; border-radius: 1.5mm; padding: 1.2mm 1.5mm; background: #fafbfc; }
.lt { font-weight: 700; color: #1f3b57; font-size: 8.6pt; margin-bottom: .8mm; } .lt small { font-weight: 400; color: #5c6e76; font-size: 7pt; }
.li { display: flex; flex-wrap: wrap; gap: 1mm; } .it { border: 1px solid #c5cae9; background: #fff; border-radius: 1mm; padding: .5mm 1.2mm; line-height: 1.3; }
.li.g5 { display: grid; grid-template-columns: repeat(5, 1fr); } .li.g5 .it { text-align: center; padding: 1mm .5mm; border-color: #9fa8da; }
.l-ui { background: #f1f8ff; border-color: #64b5f6; } .l-form { background: #fff8f0; border-color: #ffb74d; } .l-ctx { background: #eef0fb; border: 2px solid #5c6bc0; }
.l-ad .it, .l-br .it, .l-i18n .it { width: 100%; } .l-i18n { background: #faf2fc; border-color: #ce93d8; }
.ar1 { text-align: center; color: #5c6bc0; font-weight: 700; margin: .6mm 0; } .ar2, .ar3 { display: flex; justify-content: space-around; color: #3949ab; font-size: 7.3pt; margin: .8mm 0; }
.g3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.5mm; }
.fmap { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.5mm; } .fc { border: 1.2px solid #9fa8da; border-radius: 1.5mm; padding: 1mm 1.5mm; background: #fff; }
.fc .ft { font-weight: 700; color: #283593; font-size: 8.5pt; border-bottom: 1px solid #e0e3f5; margin-bottom: .6mm; } .fc ul { margin: 0; padding-left: 3.5mm; } .fc li { font-size: 7.2pt !important; line-height: 1.3 !important; margin: 0; }
.froot { grid-column: 2; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; background: #3949ab; color: #fff; border-radius: 3mm; font-weight: 700; font-size: 11pt; }
.froot small { font-weight: 400; font-size: 7.3pt; opacity: .85; margin-top: 1mm; }
.life { font-size: 7.3pt; } .lr { display: grid; grid-template-columns: 34mm 1fr; gap: 1.5mm; align-items: center; margin: .8mm 0; }
.lbar { position: relative; height: 4.6mm; background: #f1f3f4; border-radius: .6mm; } .lbar i { position: absolute; left: 0; top: 0; bottom: 0; border-radius: .6mm; opacity: .4; }
.lbar em { position: relative; font-style: normal; padding-left: 1.5mm; line-height: 4.6mm; color: #1f2d33; font-weight: 600; white-space: nowrap; }
.ln2 { font-weight: 600; } .lh { display: grid; grid-template-columns: 34mm repeat(5, 1fr) 0; font-size: 6.5pt; color: #78909c; text-align: right; border-bottom: 1px dashed #cfd8dc; }
.res .rc { border: 1.4px solid; border-radius: 1.5mm; padding: 1mm 1.5mm; font-size: 7.4pt; line-height: 1.32; } .res { margin-top: 1.5mm; }
'''
html = page('FrontEnd のステータス 概要', '仕組み・機能・グローバル状態・画面切替時の状態の引き継ぎを図で 1 枚に（詳細は A4 の詳細説明書 DEV-05、16〜16-4）',
            'DV-FS', body, 'ソース：frontend/src/state/AppContext.tsx・screens.ts、App.tsx、form/FormContext.tsx、components/layout、i18n/index.tsx。画面切替の動き（タブ・スクロール・絞り込み・移動の確認）はデモ版で確認（2026-12-04）', CSS + X)
print(to_pdf('17_FrontEndステータス概要_開発者', html))
