"""UI 改善提案書（医療現場の視点）A4 縦"""
import sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / 'dev'))
import common
from common import build, cover, table

common.OUT = HERE / 'out'
common.OUT.mkdir(exist_ok=True)
IMG = (HERE / 'img').as_uri()

common.CSS += '''
.shot { text-align:center; margin: 2mm 0 1mm; break-inside: avoid; }
.shot img { max-width: 100%; border: 1px solid #c9d3da; }
.num { display:inline-block; width:4.6mm; height:4.6mm; line-height:4.6mm; border-radius:50%; background:#dc1e1e; color:#fff; font-size:7.5pt; font-weight:700; text-align:center; margin-right:1mm; }
.ann { font-size: 8.6pt; margin: 0 0 3mm; }
.ann div { margin: .6mm 0; }
.mock { border:1px solid #c9d3da; border-radius:1.5mm; padding:3mm; margin:2mm 0 3mm; background:#fbfcfd; break-inside: avoid; }
.mock .t { font-size:8pt; color:#5c6e76; font-weight:700; margin-bottom:1.5mm; }
.ba { display:grid; grid-template-columns: 1fr 1fr; gap:3mm; }
.ba > div { border:1px solid #d3dbe0; border-radius:1.5mm; padding:2mm; background:#fff; }
.ba .h { font-size:7.8pt; font-weight:700; margin-bottom:1.2mm; }
.ba .bad .h { color:#b3261e; } .ba .good .h { color:#2e7d32; }
.sw { display:inline-block; width:9mm; height:4.5mm; border:1px solid #9aa; vertical-align:middle; margin-right:1.5mm; border-radius:.6mm; }
.chip { display:inline-flex; align-items:center; gap:1mm; border-radius:1mm; padding:.4mm 2mm; font-size:8pt; font-weight:700; margin:.5mm 1mm .5mm 0; }
.c-al { background:#fde7e7; color:#9b1c1c; border:1px solid #e8a3a3; }
.c-wa { background:#fff1db; color:#8a4b00; border:1px solid #e9bf7d; }
.c-in { background:#e9f1fb; color:#1d4f86; border:1px solid #a9c4e4; }
.c-ok { background:#eaf5ec; color:#2e6b3a; border:1px solid #a9d2b2; }
.seg { display:inline-flex; border:1px solid #9fb0c0; border-radius:1mm; overflow:hidden; font-size:8pt; vertical-align:middle; }
.seg span { padding:.4mm 2.4mm; border-left:1px solid #c5d0db; background:#fff; color:#33475a; }
.seg span:first-child { border-left:0; }
.seg span.on { background:#2f6db0; color:#fff; font-weight:700; }
.labv { display:inline-flex; align-items:center; gap:1mm; font-size:8.4pt; margin-right:3mm; }
.labv .v { display:inline-block; min-width:12mm; text-align:right; padding:0 1.2mm; border:1px solid #b9c4ce; background:#fff; }
.labv .lo, .labv .hi { font-weight:700; }
.labv .hi { color:#b3261e; } .labv .lo { color:#1d5fa8; }
.lv1 .v { background:#fff4f4; } .lv2 .v { background:#ffe0e0; border-color:#e08a8a; } .lv3 .v { background:#ffd0d0; border:2px solid #c62828; }
.labv .rg { color:#7a8a91; font-size:7pt; }
.ba > div.dk, .dk { background:#1e252c; color:#d7dee5; border-radius:1.5mm; padding:2.5mm; font-size:8pt; }
.dk .p { background:#262f38; border:1px solid #3a4652; border-radius:1mm; padding:1.5mm 2mm; }
.dk .i { display:inline-block; background:#1a2128; border:1px solid #4a5866; color:#e6ecf1; padding:0 1.5mm; min-width:12mm; text-align:right; }
.ba > div.lt, .lt { background:#eef2f5; color:#22303c; border-radius:1.5mm; padding:2.5mm; font-size:8pt; }
.lt .p { background:#f8fafb; border:1px solid #cfd8e0; border-radius:1mm; padding:1.5mm 2mm; }
.lt .i { display:inline-block; background:#fff; border:1px solid #b6c2cd; padding:0 1.5mm; min-width:12mm; text-align:right; }
.navm { display:inline-block; width:44mm; background:#1f3b57; color:#fff; font-size:8pt; border-radius:1mm; padding:1mm 0; vertical-align:top; }
.navm .g { color:#9fc3e8; font-size:7pt; padding:1mm 2.5mm .3mm; letter-spacing:.05em; }
.navm .it { padding:.6mm 2.5mm .6mm 4mm; display:flex; justify-content:space-between; }
.navm .it.on { background:#2f6fb0; }
.navm .st { font-size:7.5pt; }
.card { border:1px solid #b9c7d6; border-left:4px solid #2f6db0; border-radius:1mm; background:#fff; padding:1.5mm 2.5mm; font-size:8pt; }
.flow { display:flex; align-items:stretch; gap:1.5mm; flex-wrap:wrap; }
.flow .n { border:1px solid #c5d2de; background:#f5f8fb; border-radius:1mm; padding:1mm 2mm; min-width:22mm; }
.flow .n b { display:block; color:#1f3b57; font-size:7.4pt; }
.flow .ar { align-self:center; color:#7d93a5; font-weight:700; }
.dlg { border:1px solid #4d6b8a; border-radius:1mm; width:105mm; background:#fff; font-size:8.2pt; }
.dlg .hd { background:#24527f; color:#fff; padding:1mm 2.5mm; font-weight:700; }
.dlg .bd { padding:2mm 2.5mm; }
.dlg .ft { display:flex; justify-content:flex-end; gap:1.5mm; padding:1.5mm 2.5mm; background:#f3f6f9; border-top:1px solid #d3dbe0; }
.b { border:1px solid #95a4b5; border-radius:.8mm; padding:.4mm 2.5mm; background:#fff; }
.b.pr { background:#2f6db0; color:#fff; border-color:#22578c; font-weight:700; }
.b.dg { color:#8e1f17; border-color:#c97b76; background:#fdeceb; }
.st-b { display:inline-flex; align-items:center; gap:1mm; border-radius:3mm; padding:.2mm 2.2mm; font-size:7.8pt; font-weight:700; margin-right:1.5mm; }
'''

PR = {'高': '<span class="tag t-ng">高</span>', '中': '<span class="tag" style="background:#ef8f00">中</span>', '低': '<span class="tag t-gr">低</span>'}


def items(rows):
    out = [(f'<b>{i}</b>', a, b, c, PR[p], s) for i, a, b, c, p, s in rows]
    return table(['ID', '現状・気づいた点', '提案', '効果', '優先', '規模'], out,
                 ['nw', '', '', '', 'c', 'c'], ['11mm', '52mm', '58mm', '37mm', '9mm', '9mm'])


def shot(f, cap, w='100%'):
    return f'<div class="shot"><img src="{IMG}/{f}" style="width:{w}"></div><div class="cap">{cap}</div>'


def ann(*xs):
    return '<div class="ann">' + ''.join(f'<div><span class="num">{i}</span>{t}</div>' for i, t in enumerate(xs, 1)) + '</div>'


def sw(c):
    return f'<span class="sw" style="background:{c}"></span><code>{c}</code>'


B = []
# ------------------------------------------------------------ 0
B.append('''<h1 class="nobreak" id="s0" style="break-before:page">0　この文書について</h1>
<h2 id="s0-1">目的と範囲</h2>
<p>心カテーテルレポートシステムの画面（UI）を、<b>カテ室・病棟・医局で実際に使う医師・看護師・技師・入力担当（秘書）の視点</b>で見直し、改善点と追加するとよい機能を提案します。
ご指定の 6 つの観点で整理しました。</p>''' + table(['章', '観点', '主に見たこと'], [
    ['1', 'まとめ', '現在の評価と、優先して取り組む 12 件'],
    ['2', '使い易さ', '操作の手数・迷い・誤操作・文字の大きさ・日付と数値の入れ方'],
    ['3', '先生の目が疲れない配色', '暗いカテ室での眩しさ、色の意味の重なり、点滅、細かい文字、色だけに頼る表示'],
    ['4', '入力の一貫性', '選択肢の並び・部品の使い分け・単位・必須の示し方・ボタンの書き方'],
    ['5', '重要データの分かりやすさ・見落とし防止', 'アレルギー・腎機能・異常値・造影剤量と線量・状態・確定前の確認'],
    ['6', '関連データの表現', '病変のつながり・冠動脈の図・前後比較・時間の流れ・過去との比較'],
    ['7', 'データの分類・分かりやすさ', 'メニューとタブのまとめ方・画面の中の区分・一覧の列'],
    ['8', '進め方', '3 段階の案と、現場での確認事項'],
], ['c', 'nw', ''], ['10mm', '52mm', None]) + '''
<h2 id="s0-2">調べ方</h2><ul>
<li><b>画面</b>：デモ版（demo/cath-report-demo.html）に医師（山田 太郎）でログインし、サンプル患者「大動 脈男」（2026/11/08・AMI・CAG/PCI/PCPS/IABP）を開いて撮影しました（1600×900）。</li>
<li><b>ソース</b>：frontend/src/styles.css（配色・文字の大きさ）、form/fields.tsx（入力部品）、constants/options.ts（選択肢）、各画面のコード。色のコントラスト比は WCAG 2.x の計算式で算出しました。</li>
<li>画面写真の日付・時刻は、撮影に使ったブラウザの言語設定のため「月/日/年」「AM/PM」で表示されています（日付入力はブラウザ標準の部品のため、端末の設定で表示が変わります。→ U-06）。</li></ul>
<h2 id="s0-3">表記</h2>''' + table(['項目', '意味'], [
    ['優先 ' + PR['高'], '患者安全・見落とし・誤操作に関わる。または小さな手間で効果が大きい'],
    ['優先 ' + PR['中'], '毎日の手間・疲れを大きく減らす'],
    ['優先 ' + PR['低'], 'あると便利。順に検討する'],
    ['規模 S／M／L', 'おおよその開発量。S＝数日以内、M＝1〜4 週間、L＝1 か月超'],
    ['ID', 'U＝使い易さ、C＝配色、I＝一貫性、A＝重要データ、R＝関連データ、D＝分類'],
    ['<span class="num">1</span>', '画面写真の中の番号。写真の下の説明と対応'],
], widths=['30mm', None]) + '''
<div class="note">配色の値・目安の数値（造影剤量の比・線量の閾値など）は例です。施設の決まりと、実際に使う先生方の確認で決めてください。</div>''')

# ------------------------------------------------------------ 1
B.append('''<h1 id="s1">1　まとめ</h1>
<h2 id="s1-1">現在の UI の評価</h2>
<div class="cols"><div class="ok"><b>よいところ</b><ul>
<li>紙の様式に近い高密度の配置で、慣れた人は 1 画面で多くを入力できる</li>
<li>全画面で共通の骨格（トップバー・メニュー・患者属性・カテ履歴）</li>
<li>他の画面が主の項目は「薄い青＋点線」と「〇〇で編集 →」で区別している</li>
<li>検査値の基準外・D2B 90 分超・HBR などは色で知らせる</li>
<li>未保存は保存ボタンの赤、画面移動の前に確認、ログイン期限切れでも入力が残る</li>
<li>ACC/AHA Type・病変成功・JCS 区分などの自動提案</li></ul></div>
<div class="warn"><b>主な課題</b><ul>
<li>造影剤アレルギー・腎機能低下などの安全情報が、入力した画面以外に出ない</li>
<li>異常値はピンクの背景だけで、高い・低い・程度が分からない</li>
<li>ピンクが 4 つ、黄色が 3 つの意味に使われ、色の意味が重なる</li>
<li>暗いカテ室では白い面が眩しい。保存ボタンが点滅し続ける</li>
<li>二択・三択の並びが「−/+」「有/無」「Yes/No」で、陰性と陽性の位置が画面で逆</li>
<li>画面移動の確認の「取消」と「キャンセル」は意味が近く、取り違えやすい</li>
<li>病変の情報が CAG・PCI・Pressure/IVUS に分かれ、つながりが見えない</li></ul></div></div>
<h2 id="s1-2">優先して取り組む 12 件</h2>''' + table(['順', 'ID', '内容', '観点', '優先', '規模'], [
    ['1', 'A-01', '患者属性ヘッダに「安全情報の帯」（アレルギー・腎機能・感染症・抗血栓薬・DNAR）', '重要', PR['高'], 'S'],
    ['2', 'U-01', '画面移動の確認を「保存して移動／変更を破棄して移動／この画面に戻る」に', '使い易さ', PR['高'], 'S'],
    ['3', 'A-02', '異常値に ↑↓ と 3 段階の強さ、基準値を表示', '重要', PR['高'], 'S'],
    ['4', 'I-01', '二択・三択の並びと語を全画面で統一（陰性 → 陽性 → 不明）', '一貫性', PR['高'], 'M'],
    ['5', 'C-02', '1 つの色に 1 つの意味（色の割り当て表を決める）', '配色', PR['高'], 'S'],
    ['6', 'C-01', '暗いカテ室向けの配色（ダーク）と、明るい部屋向けの眩しさを抑えた配色', '配色', PR['高'], 'M'],
    ['7', 'A-03', '造影剤量／eGFR の比と線量の目安を表示', '重要', PR['高'], 'M'],
    ['8', 'C-04', '保存ボタンの点滅を数回で止める', '配色', PR['中'], 'S'],
    ['9', 'U-03', '文字の大きさを 3 段階で選べるように（既定を 1 段大きく）', '使い易さ', PR['中'], 'S'],
    ['10', 'D-01', 'メニューを業務の段階でまとめ、入力の進み具合を表示', '分類', PR['中'], 'S'],
    ['11', 'R-01', '病変カード：1 つの病変の CAG → FFR → PCI → IVUS を 1 か所で見る', '関連', PR['中'], 'L'],
    ['12', 'R-02', 'CAG の区域表と連動する冠動脈の図', '関連', PR['中'], 'M'],
], ['c', 'nw', '', 'c', 'c', 'c'], ['8mm', '12mm', None, '16mm', '10mm', '10mm']))

# ------------------------------------------------------------ 2 使い易さ
B.append('''<h1 id="s2">2　使い易さ</h1>
<h2 id="s2-1">画面移動の確認ダイアログ</h2>''' + shot('f_guard.png', '図 2-1　未保存のまま別の画面へ移るときの確認（現在）', '70%') + ann(
    '「取消」（変更を捨てて移動）と「キャンセル」（この画面に戻る）は、日本語ではどちらも「やめる」の意味で、急いでいると取り違えやすい。青く目立つのは「キャンセル」。保存してから移る選択肢は無い。') + '''
<div class="mock"><div class="t">提案：ボタンの言葉を「何が起きるか」で書き、保存して移動を加える</div>
<div class="dlg"><div class="hd">保存していない変更があります（3 項目）</div><div class="bd">カテ記録：造影剤量・透視時間・HbA1c<br><span style="color:#5c6e76">移動する前に、変更をどうするか選んでください。</span></div>
<div class="ft"><span class="b dg">変更を破棄して移動</span><span class="b">この画面に戻る</span><span class="b pr">保存して移動</span></div></div></div>
<h2 id="s2-2">提案一覧</h2>''' + items([
    ('U-01', '確認ダイアログは「取消」「キャンセル」の 2 つ。意味が近く、取り違えると入力が消える。保存して移動はできない',
     '「保存して移動」（既定）「この画面に戻る」「変更を破棄して移動」の 3 つにする。変更した項目の名前と数を本文に出す',
     '入力の消失と、保存のための往復を減らす', '高', 'S'),
    ('U-02', '一覧の全行の右端に赤い ✖（削除）が常に表示される（確認はある）',
     '削除は行を開いた画面のメニューの中へ移す。一覧には出さない',
     '誤って削除しかけることを防ぐ。一覧の赤が減り落ち着く', '中', 'S'),
    ('U-03', '基本の文字は 12px。補足・単位などに 9〜10.5px が約 20 か所、11px が 31 か所（styles.css）。文字の大きさの設定は無い',
     '設定に「文字の大きさ：標準／大／特大」を追加（例：13・14・15px）。補足の文字は 11px 以上にする',
     '老眼・離れた位置からの確認でも読める', '中', 'S'),
    ('U-04', 'キー操作は Ctrl+S（保存）のみ',
     'Enter で次の欄へ、Alt＋数字で画面の切替、Ctrl＋→ で次のタブ。ショートカットの一覧を「？」で表示',
     '入力担当がキーボードだけで速く入力できる', '低', 'S'),
    ('U-05', 'メニューは「入力のある画面」を黄色の文字にするだけ。どこまで終わったかは分からない',
     '各画面に進み具合の印（○ 未入力・◐ 入力中・● 必要な項目がそろった）を出す（→ D-01 の図）',
     '入力漏れに早く気づく。引き継ぎがしやすい', '中', 'S'),
    ('U-06', '日付・時刻はブラウザ標準の部品で、表示形式が端末の言語設定に依存する（例：月/日/年・AM/PM）。年の入力が手間',
     '表示を「2026/11/08」「14:05」に固定。数字 8 桁（20261108）・4 桁（1405）の入力を受け付け、「今日」「今」ボタンを付ける',
     '端末による違いをなくし、日付の取り違えを防ぐ', '中', 'M'),
    ('U-07', '数値の欄も文字の欄（type=text）で、全角数字・文字・単位も入る',
     '全角を半角に自動変換、数字以外は入れない。あり得ない値（例：EF 120%）は入力時に確認',
     '集計できない値・桁違いを防ぐ', '中', 'S'),
    ('U-08', '画面の幅に対して配置が固定。PCI（基本）は下半分が空き、Pressure/IVUS は縦に長い 1 列で右側が空く',
     '画面の幅に合わせて 2 列に並べる。病変が増えたら横に並べる',
     'スクロールが減る', '低', 'M'),
    ('U-09', '同じ患者の前回の値を使う「前回からコピー」はあるが、どの欄に何が入ったかは見えにくい',
     'コピーで入った欄に小さな印（例：「前回」）を付け、確認したら消える',
     '前回の値の確認漏れを防ぐ', '低', 'S'),
]))

# ------------------------------------------------------------ 3 配色
B.append('''<h1 id="s3">3　先生の目が疲れない配色</h1>
<p>カテ室では透視・造影の画面を見るために照明を落とすことが多く、明るい白い画面は瞳孔の調節を繰り返させ、眩しさと疲れの原因になります。
また、色の意味が重なると、見るたびに「どの意味の色か」を考えることになり、これも疲れと見落としにつながります。</p>
<h2 id="s3-1">いまの色と意味（ソースから）</h2>''' + table(['色', '使われている意味', '気づいた点'], [
    [sw('#ffc9cf'), '検査値などの基準外（異常値）', '<b>ピンク系が 4 つの意味</b>'],
    [sw('#ffb3d1'), '必須の欄が未入力（患者 ID・氏名）', '異常値とほぼ同じ色'],
    [sw('#ffd6f2'), 'CAG の有意狭窄の列（75〜100%）', '同上'],
    [sw('#c2185b'), '状態「確定」の文字・有意狭窄の区域名', '同上'],
    [sw('#fff59d'), '変更した欄（確認で「キャンセル」した後）', '<b>黄色系が 3 つの意味</b>'],
    [sw('#ffd77a'), 'メニュー：入力のある画面', '同上'],
    [sw('#fff8d6'), '照合の状態（未照合・照合済の両方の枠）', '同上。未照合と照合済が同じ枠'],
    [sw('#d93025'), '未保存（保存ボタン。1.6 秒ごとに点滅）／緊急の文字', '赤は 2 つの意味'],
    [sw('#f39a3d'), 'QCA などの「取得」ボタン', '彩度が高く目立ちすぎる'],
    [sw('#ffffff'), '作業面（パネル・入力欄）', '暗い部屋では眩しい'],
    [sw('#333333'), 'CAG の区域表・Pressure の表の太い罫線（1.5〜2px）', '他の表は淡い罫線で、強さがそろわない'],
], ['nw', '', ''], ['42mm', '72mm', None]) + '''
<h2 id="s3-2">文字のコントラスト（WCAG 2.x の比）</h2>''' + table(['表示', '文字色／背景', 'コントラスト比', '評価'], [
    ['本文', '#1b2633 ／ #ffffff', '15.3 : 1', '十分。暗い部屋ではむしろ強すぎる（眩しさ）'],
    ['補足・単位', '#66727f ／ #ffffff', '4.9 : 1', '基準（4.5）は満たすが、10px 前後の小さい文字では読みにくい'],
    ['繰り返しの件数「1/5」', '#6b7b8a ／ #ffffff', '4.4 : 1', '基準未満・10px'],
    ['状態「未照合」', '#d32f2f ／ #fff8d6', '4.7 : 1', 'ぎりぎり'],
    ['タブ：入力あり（茶）', '#8a5a00 ／ #e3eaf2', '4.9 : 1', 'ぎりぎり。意味が分かりにくい'],
    ['メニュー：入力あり（黄）', '#ffd77a ／ #1f3b57', '8.4 : 1', '十分'],
    ['異常値の欄', '#1b2633 ／ #ffc9cf', '10.6 : 1', '読めるが、色だけで意味を伝えている'],
], ['', 'nw', 'c', ''], ['38mm', '36mm', '22mm', None]) + '''
<h2 id="s3-3">提案：2 つの配色を用意し、1 色 1 意味にする</h2>
<div class="mock"><div class="t">配色の例（左：明るい部屋向け、右：カテ室向けのダーク）</div><div class="ba">
<div class="lt"><b>明るい部屋向け（病棟・医局・外来）</b><div class="p" style="margin-top:1.5mm">
造影剤 <span class="i">114</span> mL　Cr <span class="i" style="background:#ffe9e9;border-color:#e3a0a0">1.18 <b style="color:#b3261e">↑</b></span><br>
作業面 #f8fafb・背景 #eef2f5・文字 #22303c（約 13 : 1）</div></div>
<div class="dk"><b>カテ室向け（ダーク）</b><div class="p" style="margin-top:1.5mm">
造影剤 <span class="i">114</span> mL　Cr <span class="i" style="border-color:#d77;color:#ffb4b4">1.18 <b>↑</b></span><br>
作業面 #262f38・背景 #1e252c・文字 #d7dee5（約 10 : 1）</div></div></div>
<p style="font-size:8.4pt;margin-top:2mm">トップバーに「明るい／暗い」の切替を置き、端末ごとに覚える（カテ室の端末は暗い配色を既定に）。純白・純黒は使わず、文字のコントラストは 7〜13 : 1 程度に収める。</p></div>
''' + table(['意味', '提案の色（明るい配色）', '色以外の印'], [
    ['危険・中止すべき（アレルギー・危険値・削除）', sw('#c62828') + '赤（枠・文字）', '⚠・太枠'],
    ['基準外（高い／低い）', sw('#fde3e3') + '薄い赤 ／ ' + sw('#e3eefb') + '薄い青', '↑ ↓'],
    ['注意（目安超え・未確認）', sw('#ef8f00') + '橙', '！'],
    ['未入力の必須', '色を付けない（白）＋左に赤い点', '●'],
    ['変更した欄（未保存）', sw('#fff3b0') + '薄い黄（この意味だけに使う）', '左端の黄色の線'],
    ['参照（他の画面が主）', sw('#e8f0f6') + '薄い青＋点線（いまのまま）', '🔗'],
    ['自動計算の値', sw('#eef2f6') + '灰色（いまのまま）', 'ƒ'],
    ['CAG の有意狭窄', '狭窄度の段階で濃さを変える（青系または紫系）', '数字を常に表示'],
    ['状態：入力中／確定／照合済', '灰青／緑／青（形も変える）', '✎／🔒／✓'],
], ['', '', 'nw'], ['60mm', '72mm', None]) + '<h2 id="s3-4">提案一覧</h2>' + items([
    ('C-01', '作業面は白（#ffffff）の広い面で、本文のコントラストは 15.3 : 1。暗いカテ室では眩しい。配色の切替は無い',
     '「明るい部屋向け」（白を少し落とす）と「カテ室向けのダーク」の 2 つを用意し、トップバーで切替（端末ごとに記憶）',
     '眩しさ・目の疲れを減らす。透視画面との行き来が楽になる', '高', 'M'),
    ('C-02', 'ピンク系が 4 つ（異常値・必須未入力・有意狭窄・確定）、黄色系が 3 つ（変更・入力あり・照合の枠）の意味に使われる',
     '上の表のように 1 色 1 意味に整理し、色の割り当て表を UI の決まりとして残す',
     '色を見ただけで意味が分かる。見落としが減る', '高', 'S'),
    ('C-03', '基準外・有意狭窄・入力あり・状態を色だけで示している',
     '色と一緒に記号（↑↓・⚠・●・✓・🔒）を付ける',
     '色の見え方が違う人（日本人男性の約 5%）にも伝わる。モノクロ印刷でも分かる', '中', 'S'),
    ('C-04', '未保存の保存ボタンが 1.6 秒周期で点滅し続ける（animation: pulse infinite）',
     '点滅は変更した直後の 3 回で止め、以後は赤のままにする。未保存の時間（例：「5 分前から未保存」）を添える',
     '視界の端の動きによる疲れ・気の散りを防ぐ', '中', 'S'),
    ('C-05', 'CAG の区域表・Pressure の表は黒の太線（#333・#222、1.5〜2px）、他の表は淡い線',
     '罫線は灰色の 2 段階（区切り用の濃いめ・行用の淡い）にそろえる',
     '表の強さがそろい、目がちらつかない', '低', 'S'),
    ('C-06', '彩度の高い色の面（オレンジの「取得」、赤の ✖、赤字の注意書き）が多い',
     '操作のボタンは落ち着いた色にし、強い色は「危険・注意」だけに使う',
     '本当に大事な赤が目立つ', '低', 'S'),
    ('C-07', 'パネルの見出しは淡い青のグラデーション。入力欄の枠も淡く、欄の切れ目が分かりにくい所がある',
     'グラデーションをやめて単色に。入力欄の枠は 1 段濃くし、フォーカス中の欄は太い青枠に',
     'どこに入力しているかがすぐ分かる', '低', 'S'),
]))

# ------------------------------------------------------------ 4 一貫性
B.append('''<h1 id="s4">4　入力の一貫性</h1>
<h2 id="s4-1">選択肢の並びと語</h2>''' + shot('f_radio.png', '図 4-1　左：カテ記録（危険因子・既往歴）、右：PCI（病変形態）', '96%') + ann(
    '危険因子は「− ＋ 不明」（陰性が左）。',
    '既往歴・併存症は「有 無 不明」（陽性が左）。同じ画面の同じ高さで、左右の意味が逆になる。',
    'PCI の病変形態は英語の「Yes No」（陽性が左）。') + table(['選択肢のセット', '並び', '使用箇所（画面のコード）'], [
    ['PM_OPTS・PM2_OPTS（− ＋ 不明）', '陰性 → 陽性', '36 か所'],
    ['UMU_OPTS・UM_OPTS（有 無 不明）', '陽性 → 陰性', '15 か所'],
    ['YN_OPTS（Yes No）', '陽性 → 陰性', '7 か所'],
    ['SMOKING_OPTS（− ＋ 過去 不明）', '陰性 → 陽性', '3 か所'],
], ['', 'nw', 'c'], ['70mm', '30mm', None]) + '''
<div class="mock"><div class="t">提案：全画面で「なし → あり → 不明」の順・同じ語・同じ見た目（押しやすいボタン型）</div>
<div class="ba"><div class="bad"><div class="h">いま</div>DM ○− ●+ ○不明　／　心筋梗塞 ●有 ○無 ○不明　／　Calcification ●Yes ○No</div>
<div class="good"><div class="h">提案</div>DM <span class="seg"><span>なし</span><span class="on">あり</span><span>不明</span></span>　心筋梗塞 <span class="seg"><span>なし</span><span class="on">あり</span><span>不明</span></span><br>
<span style="font-size:7.4pt;color:#5c6e76">※ 保存する値（コード）は変えず、表示と並びだけをそろえる（過去データの移行は不要）</span></div></div></div>
<h2 id="s4-2">提案一覧</h2>''' + items([
    ('I-01', '二択・三択の並びと語が 3 通り（上の表）。陰性と陽性の位置が画面で逆になる',
     '全画面で「なし → あり → 不明」（または「− → ＋ → 不明」）の並び・同じ語に統一。ラジオではなくボタン型（押す範囲が広い）に',
     '手が覚えた位置で誤って逆を選ぶことを防ぐ', '高', 'M'),
    ('I-02', '入力の部品：プルダウン（約 30 か所）・ラジオ（約 80）・候補付きの自由入力（約 100）が混在し、同じ種類の値でも画面で違う（例：Angulation は自由入力）',
     '決まりを作る：2〜4 択はボタン型、5 択以上はプルダウン、候補にない値も入る項目だけ候補付き自由入力',
     '入れ方を迷わない。集計できない自由記載が減る', '中', 'M'),
    ('I-03', '単位の表示がそろっていない。血行動態の HR・CO・CI など、Pressure/IVUS の Tmn・IMR などには欄の横に単位が無い',
     '単位のある数値の欄には、すべて右に単位を表示（mmHg・bpm・L/min・mL・mGy・分・秒・%・mm）',
     '単位の取り違えを防ぐ', '中', 'S'),
    ('I-04', '必須の示し方：患者 ID・氏名だけ未入力でピンクの背景。確定に必要な項目には印が無い',
     '必須は項目名の左に赤い「●」で統一。確定に必要な項目は「確」の小さな印',
     '入れるべき欄が最初から分かる', '中', 'S'),
    ('I-05', '項目名の言語が混在（PCI の病変形態・Pressure/IVUS は英語、カテ記録は日本語。同じ画面に「アプローチ」と「Approach」）',
     '学会・論文で英語が定着した語（FFR・TIMI・Syntax など）は英語、それ以外は日本語に。必要なら「Calcification（石灰化）」と併記',
     '読み替えの手間を減らす。看護師・入力担当にも分かる', '低', 'M'),
    ('I-06', '繰り返しの追加ボタンの書き方が画面で違う（「＋ 追加 1/5」「＋ 病変 1/5」「＋ Lesion 1/5」「＋ 側副血行を追加 1/5」）',
     '「＋ ○○を追加（1/5）」の形にそろえ、同じ位置（一覧の下）に置く', '迷わない', '低', 'S'),
    ('I-07', '自動で値を入れるボタンの語と色が様々（「取得」橙・「数値取得」「採血取得」「所見から算出」「カテ記録のアプローチを反映」）',
     '「⤓ 取込」（他の場所から写す）と「ƒ 計算」（計算する）の 2 種類の見た目にそろえる',
     '押すと何が起きるかが分かる', '低', 'S'),
    ('I-08', '時刻の入れ方：手技開始・終了は時刻の部品、AMI の時刻は日付＋時刻、ほかに文字で入れる欄もある',
     '時刻はすべて同じ部品・同じ形式（24 時間・「今」ボタン）に', '入れ方を迷わない', '中', 'S'),
]))

# ------------------------------------------------------------ 5 重要データ
B.append('''<h1 id="s5">5　重要データの分かりやすさ・見落とさないように</h1>
<h2 id="s5-1">いまの画面で起きうる見落とし（サンプル患者の例）</h2>''' + shot('f_cath.png', '図 5-1　カテ記録（造影剤量を 300 mL に変更して確認で「キャンセル」した状態）') + shot('f_allergy.png', '図 5-2　患者情報入力：アレルギー（造影剤：蕁麻疹 2019・ヨード）', '62%') + ann(
    '患者属性（全画面の上部）には氏名・ID・年齢などだけで、<b>造影剤アレルギー（図 5-2 <span class="num">6</span>）・ヨードアレルギー・慢性腎臓病（G3b）は出ない</b>。CAG・PCI の画面ではこれらを見ることができない。',
    '造影剤 300 mL は黄色（変更した欄）で表示されるだけ。eGFR 42 との比（約 7.1）に対する注意は無い。',
    '基準外の検査値はすべて同じピンク。Cr 1.18（高い）と GFR 42（低い）、HbA1c 8.0 の区別・程度が分からない。',
    '未保存の保存ボタンは赤く点滅し続ける（→ C-04）。',
    '透視時間・総線量（1,920 mGy）にも目安の表示は無い。') + '''
<h2 id="s5-2">提案：安全情報の帯と、異常値の示し方</h2>
<div class="mock"><div class="t">患者属性の下に、全画面共通の「安全情報の帯」を置く（データが無いときは「未確認」と出す）</div>
<div style="border:1px solid #c9d3da;border-radius:1mm;padding:1.5mm 2mm;background:#fff">
<span style="font-size:8.4pt"><b>大動 脈男</b>　66 歳 M　ID 0001234569　身長 158・体重 85・BSA 1.86</span><br>
<span class="chip c-al">⚠ 造影剤アレルギー（蕁麻疹 2019）</span><span class="chip c-al">⚠ ヨード</span><span class="chip c-wa">！ eGFR 42（G3b）・Cr 1.18</span><span class="chip c-in">HBs − ／ HCV − ／ HIV − ／ 梅毒 −</span><span class="chip c-in">抗血栓薬：未入力</span><span class="chip c-ok">DNAR なし</span></div>
<div class="t" style="margin-top:3mm">異常値：向き（↑↓）と 3 段階の強さ、基準値を小さく表示</div>
<span class="labv lv1">Cr<span class="v">1.18</span><span class="hi">↑</span><span class="rg">0.6–1.1</span></span>
<span class="labv lv2">eGFR<span class="v">42</span><span class="lo">↓</span><span class="rg">≥60</span></span>
<span class="labv lv3">K<span class="v">6.4</span><span class="hi">↑↑</span><span class="rg">3.5–5.0</span></span>
<span class="labv">Na<span class="v">140</span><span class="rg">135–145</span></span>
<div style="font-size:7.6pt;color:#5c6e76;margin-top:1mm">薄い色＝基準外、濃い色＝要注意、太枠＝危険値（施設の基準で設定）。基準値の例は仮の値</div>
<div class="t" style="margin-top:3mm">造影剤量と線量の目安（カテ記録・PCI の画面の上部にも表示）</div>
<span class="chip c-wa">！ 造影剤 300 mL ／ eGFR 42 ＝ 7.1（目安 3.7 を超過）</span><span class="chip c-in">総線量 1,920 mGy（目安 3,000 mGy まで）</span><span class="chip c-in">透視 36 分</span></div>
<h2 id="s5-3">状態の表示</h2>''' + shot('f_list.png', '図 5-3　一覧') + ann(
    '「緊急」は赤い文字だけ。行は他と同じ見た目。',
    '状態は「入力中」（青い文字）と「確定」（赤紫の文字）で、形は同じ。',
    '「未照合」と「照合済」は同じ黄色の枠で、文字の色だけが違う。',
    '全行に赤い ✖（削除）が並び、赤が多い（→ U-02）。') + '''
<div class="mock"><div class="t">提案：状態は「色＋記号＋形」で区別する</div>
<span class="st-b" style="background:#eef2f6;color:#3d5566;border:1px solid #b9c7d6">✎ 入力中</span>
<span class="st-b" style="background:#e3f2e6;color:#1f6a35;border:1px solid #8cc69b">🔒 確定</span>
<span class="st-b" style="background:#fff;color:#8a4b00;border:1px dashed #e0a24a">○ 未照合</span>
<span class="st-b" style="background:#e5efff;color:#1d4f86;border:1px solid #94b5e0">✓ 照合済</span>
<span class="st-b" style="background:#c62828;color:#fff">緊急</span>
<span style="font-size:7.6pt;color:#5c6e76">　緊急の行は左端に赤い帯</span></div>
<h2 id="s5-4">提案一覧</h2>''' + items([
    ('A-01', '患者属性ヘッダにアレルギー・腎機能・感染症・DNAR・抗血栓薬が出ない。入力は患者情報入力・カテ記録の中だけ',
     '患者属性の下に「安全情報の帯」を全画面に表示。未入力は「未確認」と出し、押すと入力画面へ',
     '造影・穿刺・投薬の前に必ず目に入る', '高', 'S'),
    ('A-02', '異常値はピンクの背景だけ。高い・低い、程度（軽度／危険値）が分からない。基準値はマウスを乗せたときの説明（title）だけ',
     '↑↓ と 3 段階の強さ（基準外・要注意・危険値）。基準値を欄の横に小さく表示。危険値は施設で設定',
     '一目で重さが分かる。危険値を見落とさない', '高', 'S'),
    ('A-03', '造影剤量・透視時間・総線量に目安の表示が無い',
     '造影剤量／eGFR の比、総線量・透視時間を目安と並べて表示し、超えたら橙で知らせる（目安は施設で設定）',
     '造影剤腎症・放射線皮膚障害の予防', '高', 'M'),
    ('A-04', '基準外の表示があるのは検査値・Pressure の指標・D2B・HBR・CREDO-Kyoto だけ。血圧（例：Ao 151/74）・LVEF・心拍数などには無い',
     '血行動態・LVEF・BNP なども同じ示し方（A-02）にする',
     '重症度の把握が速くなる', '中', 'S'),
    ('A-05', '状態の「入力中／確定」「未照合／照合済」は文字の色だけの違い',
     '色＋記号＋形で区別（上の図）。確定中の画面は上部に「🔒 確定済み」の帯（いまの案内文を強める）',
     'いま編集してよいかがすぐ分かる', '中', 'S'),
    ('A-06', '「緊急」は一覧の赤い文字だけ',
     '一覧の行の左端に赤い帯、患者属性の帯にも「緊急」を表示', '緊急例の後追いの入力を忘れない', '低', 'S'),
    ('A-07', '確定前の確認は不足項目の一覧を出すだけで、その欄へは自分で探しに行く',
     '一覧を重要度順（必須・不一致・推奨）に並べ、項目を押すとその欄へ移動して光らせる',
     '確定前の確認が速く確実になる', '中', 'M'),
    ('A-08', '変更した欄の黄色は、画面移動の確認で「キャンセル」した後だけ表示される。保存前に何を変えたかを一覧する手段が無い',
     '保存ボタンの横に変更の件数を出し、押すと変更前→変更後の一覧（監査ログと同じ形）を表示',
     '意図しない変更を保存前に見つけられる', '中', 'M'),
    ('A-09', '常に表示される赤字の注意書き（CAG の病変枝数の説明など）が多く、本当の警告と見分けにくい',
     '常に出す説明は灰色の「ⓘ」にまとめ、赤は条件に当てはまったときだけ出す',
     '赤＝いま注意、という約束が守られる', '低', 'S'),
]))

# ------------------------------------------------------------ 6 関連データ
B.append('''<h1 id="s6">6　関連データの表現</h1>
<p>1 つの病変の情報は、CAG（区域表）・PCI（Target・病変形態・Device）・Pressure/IVUS（病変 1…）・画像・Restudy に分かれて入力されます。
いまは各画面で別々に見るため、「この病変の FFR はいくつで、何を入れて、結果はどうだったか」を知るには画面を行き来する必要があります。</p>''' + shot('f_cag.png', '図 6-1　CAG の区域表（15 区域 × 約 20 列のラジオとチェック）', '62%') + ann(
    '75〜100% の列はピンクの背景（有意狭窄の列）。選んだ値は小さな丸の位置で読むしかない。',
    '有意狭窄の区域は区域名が赤紫になる（LMT5・LAD6）。',
    'JCS 区分は右端に小さく自動表示（10px）。') + '''
<div class="mock"><div class="t">提案：病変カード（どの画面でも右側に開ける）</div>
<div class="card"><b style="color:#1f3b57">病変 1　#5 LMT</b>　<span style="color:#5c6e76">（CAG：LMT5 99%・JCS 90-99%）</span>
<div class="flow" style="margin-top:1.5mm">
<div class="n"><b>CAG</b>99%　Type B2<br>石灰化あり</div><span class="ar">→</span>
<div class="n"><b>生理学的評価</b>FFR —<br>（未測定）</div><span class="ar">→</span>
<div class="n"><b>PCI</b>Direct stenting<br>DES ×1・IVUS guided</div><span class="ar">→</span>
<div class="n"><b>結果</b>99% → <b>10%</b><br>TIMI 2 → 3・成功</div><span class="ar">→</span>
<div class="n"><b>Restudy</b>予定なし<br><span style="color:#1d5fa8">＋ 予定を入れる</span></div></div></div>
<div class="t" style="margin-top:3mm">提案：冠動脈の図（AHA の区域）に狭窄度とステントを描き、区域表と連動させる</div>
<p style="font-size:8.2pt;margin:0">区域を押すとその行が選ばれ、狭窄度を選ぶと図の色と数字が変わる。PCI の Target・ステント位置も図に重ねる。図は検査報告書・カンファレンスにもそのまま使う。</p></div>
''' + items([
    ('R-01', '病変の情報が CAG・PCI・Pressure/IVUS・画像・Restudy に分かれ、病変名・番号でつないでいる',
     '「病変カード」を全画面の右側に開けるようにし、1 つの病変の流れ（CAG → 評価 → PCI → 結果 → Restudy）を 1 か所に表示。病変に共通の ID を持たせる（開発の改善提案 CL-01）',
     '病変ごとの判断・説明が速くなる。食い違いに気づく', '中', 'L'),
    ('R-02', 'CAG の所見は区域表のラジオだけ。図での表示は無い',
     'AHA 区域の冠動脈の図を区域表の横に置き、狭窄度を色と数字で表示。表と図のどちらからでも入力できる',
     '全体像が一目で分かる。報告書・説明にも使える', '中', 'M'),
    ('R-03', 'PCI の前後（Pre 99% → Post 10%、TIMI 2 → 3、Ref・MLD）は別々の欄',
     '前後を横に並べ、矢印と差を表示（例：「99 → 10%（−89）」）', '治療効果がすぐ読める', '低', 'S'),
    ('R-04', 'AMI の時刻（発症・来院・穿刺・再灌流など）は欄が並ぶだけ。D2B は計算値で表示',
     '時刻を 1 本の時間の線に並べ、区間（D2B・O2B など）の長さを表示。目標超えは橙',
     '遅れた区間が分かり、振り返りに使える', '低', 'M'),
    ('R-05', '右上のカテ履歴は日付と検査項目・緊急だけ',
     '履歴に主な値（LVEF・主な狭窄・Cr・治療）を小さく表示。2 回以上あれば推移のグラフを開ける',
     '前回との比較が画面を移らずにできる', '中', 'M'),
    ('R-06', '参照の欄（他の画面が主）は薄い青＋点線と「〇〇で編集 →」で示している（よい作り）。ただし個々の欄では主画面がマウスを乗せないと分からない',
     '参照の欄のまとまりごとに「カテ記録の値」などの小さな見出しを常に表示', '値の出どころがすぐ分かる', '低', 'S'),
    ('R-07', 'BSA・手技時間・D2B・JCS 区分・ACC/AHA 提案などの計算値の元の値・式が見えない',
     '計算値の横の「ƒ」を押すと、使った値と式を表示（例：BSA＝DuBois：身長 158・体重 85）',
     '計算値を信頼して使える。入力の誤りに気づく', '低', 'S'),
]))

# ------------------------------------------------------------ 7 分類
B.append('''<h1 id="s7">7　データの分類・分かりやすさ</h1>''' + shot('f_tabs.png', '図 7-1　PCI のタブ（10 個）') + ann(
    'PCI のタブは 10 個。「基本」〜「J-PCI」の 6 つに ▶ が付くが、意味はソースにも定義が無い。入力用のタブと「検索用」「参考資料」が同じ並びにある。') + shot('f_pw.png', '図 7-2　Pressure/IVUS（Pressure Wire）', '46%') + ann(
    'Baseline Pd/Pa〜PPG の 16 の指標が 1 列に並び、安静時・充血時・微小循環の区分が無い。Tmn（秒）・IMR などの単位の表示も無い。') + '''
<div class="mock"><div class="t">提案：メニューを業務の段階でまとめ、進み具合を表示</div>
<div class="ba"><div class="bad"><div class="h">いま（12 項目が 1 列）</div>
<div class="navm"><div class="it">一覧</div><div class="it">患者情報入力</div><div class="it on">カテ記録</div><div class="it">CAG/LVG</div><div class="it">Restudy</div><div class="it">PCI</div><div class="it">Pressure/IVUS</div><div class="it">画像</div><div class="it">PCPS</div><div class="it">カンファレンス</div><div class="it">MACE</div><div class="it">集計</div></div></div>
<div class="good"><div class="h">提案（見出し＋進み具合 ○◐●）</div>
<div class="navm"><div class="it">一覧</div><div class="g">検査の前</div><div class="it">患者情報<span class="st">●</span></div><div class="it on">カテ記録<span class="st">◐</span></div>
<div class="g">検査</div><div class="it">CAG/LVG<span class="st">●</span></div><div class="it">Pressure/IVUS<span class="st">○</span></div><div class="it">PCI<span class="st">◐</span></div><div class="it">PCPS<span class="st">●</span></div><div class="it">画像<span class="st">○</span></div>
<div class="g">検査の後</div><div class="it">カンファレンス<span class="st">○</span></div><div class="it">MACE<span class="st">○</span></div><div class="it">Restudy<span class="st">○</span></div><div class="g">まとめ</div><div class="it">集計</div></div></div></div>
<p style="font-size:7.6pt;color:#5c6e76;margin:1.5mm 0 0">並び順・まとめ方は例。実際の検査の流れ（FFR を PCI の前に測るか等）に合わせて、現場で決める。</p></div>
''' + items([
    ('D-01', 'メニューは 12 項目が 1 列。Restudy が CAG/LVG と PCI の間にあり、検査の流れの順と一致しない所がある',
     '「検査の前／検査／検査の後／まとめ」の見出しでまとめ、検査の流れの順に並べる。各項目に進み具合（U-05）',
     '次に何を入れるかが分かる。新しい人が覚えやすい', '中', 'S'),
    ('D-02', 'PCI のタブが 10 個。▶ の意味が分からない。入力用と「検索用」「参考資料」が同じ並び',
     '入力の順に並べ、▶ をやめて「入力あり」の印（●）に。「検索用」「参考資料」は右端に離すか、ボタンに',
     'タブを探す時間が減る', '中', 'S'),
    ('D-03', 'カテ記録の検査値は 4 つのタブ（入院時・退院時・血ガス/AQT・旧項目）とその中の 3 つのタブ。「旧項目」が通常の入力と並ぶ',
     '旧項目は「過去データ（閲覧のみ）」として折りたたむ。よく使う項目（Cr・eGFR・Hb・K・BNP など）を最初に',
     '必要な値をすぐ見つけられる', '低', 'S'),
    ('D-04', 'カテ記録の 1 画面に、検査当日の情報と、退院後に決まる情報（転帰・死亡日・MACE との関係など）が並ぶ',
     '時期で分ける：当日の画面には当日の情報だけ。転帰・予後は「検査の後」（MACE 側など）にまとめる（現場の運用を確認して決める）',
     '当日の入力が短くなる。後日の入力の場所が分かる', '中', 'M'),
    ('D-05', 'Pressure/IVUS の指標 16 個が 1 列で、区分が無い。Tmn・IMR などに単位の表示が無い',
     '「安静時指標」「充血時指標」「微小循環」「QCA」の見出しでまとめ、使わない区分は折りたたむ。単位を表示',
     '測定した値の場所がすぐ分かる', '低', 'S'),
    ('D-06', '一覧は 19 列。FollowUp・QCA・サマリー・提出・秘書入力確認の 5 列が同じ見た目のチェック',
     '作業の状態の 5 列を「作業」欄に小さな印でまとめる。列の表示・順番を利用者ごとに選べるように',
     '一覧が見やすくなる。役割ごとに必要な列だけ', '低', 'M'),
    ('D-07', 'パネルの見出しは同じ見た目で、患者の情報・検査の情報・医師の情報などの区別が無い',
     'まとまりの種類ごとに見出しの左端に小さな印（例：患者＝人の印、手技＝器具の印）を付ける',
     '画面の中で目的の場所を探しやすい', '低', 'S'),
]))

# ------------------------------------------------------------ 8 進め方
B.append('''<h1 id="s8">8　進め方</h1>''' + table(['段階', '内容', '主な ID', '目安'], [
    ['1　すぐ効く小さな改善', '言葉・色の割り当て・記号の追加など、画面の作りを変えずにできるもの',
     'U-01・U-02・U-03・C-02・C-03・C-04・A-01・A-02・A-05・I-03・I-04・D-02', '約 1 か月'],
    ['2　入力と配色を整える', '選択肢の統一、日付・数値の入れ方、2 つの配色、メニューの整理、確定前の確認の改善',
     'I-01・I-02・I-08・U-05・U-06・U-07・C-01・A-03・A-07・A-08・D-01・D-03〜05', '2〜3 か月'],
    ['3　関連を見せる', '病変カード、冠動脈の図、前後比較・時間の線・過去との比較',
     'R-01〜R-07・D-06', '3 か月〜（病変 ID の対応と合わせて）'],
], ['nw', '', '', 'nw'], ['36mm', None, '52mm', '22mm']) + '''
<h2 id="s8-1">現場で決めていただくこと</h2><ul>
<li><b>色の割り当て表</b>（3 章）と、カテ室の端末で暗い配色を既定にするか。実際の照明の下で、試作の画面を数人の先生に見ていただくのが確実です。</li>
<li><b>選択肢の並び</b>（I-01）：「なし → あり → 不明」か「− → ＋ → 不明」か。紙の様式との対応も考えて決めます。</li>
<li><b>危険値・目安の値</b>（A-02・A-03）：検査値の危険値、造影剤量／eGFR の目安、線量の目安。</li>
<li><b>安全情報の帯</b>（A-01）に何を出すか（アレルギー・腎機能・感染症・抗血栓薬・DNAR・妊娠の可能性 など）。</li>
<li><b>メニューの並び</b>（D-01）と、転帰・予後をどの画面で入れるか（D-04）。</li></ul>
<h2 id="s8-2">確かめ方</h2><ul>
<li>改善の前後で、同じ症例を入力する時間と、確定前の確認で出る不足の数を比べます。</li>
<li>先生方・入力担当に短いアンケート（見やすさ・疲れ・迷った所）をとります。</li>
<li>色の変更は、色の見え方のシミュレーション（色覚の多様性）とモノクロ印刷でも確認します。</li></ul>
<h2 id="s8-3">関連資料</h2><ul>
<li>改善提案書（医療現場の視点・開発の視点）：docs/開発資料/ … 本書は、その「現場の視点」のうち UI を詳しくしたもの（A-01・A-03・R-01 は CL-04・CL-05・CL-01 に対応）</li>
<li>UI レイアウト設計仕様書・設計資料（医療現場の視点）（12/01 作成）</li></ul>''')

body = '\n'.join(B)
cov = cover('UI 改善提案書', '医療現場の視点から見た画面の改善点と<br>追加するとよい機能', 'UI-IMP-01', [
    ('対象', '心カテーテルレポートシステムの画面（frontend）'),
    ('観点', '使い易さ／目が疲れない配色／入力の一貫性／重要データの見落とし防止／関連データの表現／データの分類'),
    ('提案の数', '47 件（使い易さ 9・配色 7・一貫性 8・重要データ 9・関連 7・分類 7）'),
    ('根拠', 'デモ版の画面（2026-12-02 撮影）とソース（styles.css・fields.tsx・options.ts など）'),
])
print(build('UI改善提案書_医療現場の視点_A4縦', 'UI 改善提案書（医療現場の視点）', cov, body))
