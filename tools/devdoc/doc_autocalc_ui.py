"""自動計算項目 関連画面 UI 説明書（A4 縦・DEV-04）"""
import json, pathlib
import common
from common import build, cover, table
common.DATE = '2026-12-03'

PNG = pathlib.Path(__file__).parent / 'png_ui'
MK = json.loads((PNG / 'marks.json').read_text(encoding='utf-8'))

KIND = {
    'view': ('表示のみ', '#1565c0'), 'save': ('ボタンで算出→保存', '#e65100'), 'sug': ('提案・判定', '#2e7d32'),
    'abn': ('基準外の色', '#c62828'), 'chk': ('確認・集計', '#6a1b9a'), 'mig': ('読込時の移行', '#546e7a'),
}


def tg(k):
    n, c = KIND[k]
    return f'<span class="tag" style="background:{c}">{n}</span>'


def bd(t, c, dashed=False):
    return f'<span class="bd" style="background:{c}">{t}</span>'


IN = bd('入', '#546e7a')
OP = bd('操', '#6d4c41')


def n(ac, k):
    return bd(str(int(ac)), KIND[k][1])


common.CSS += '''
.bd { display: inline-block; min-width: 5mm; height: 5mm; line-height: 5mm; border-radius: 2.5mm; color: #fff; font-weight: 700; font-size: 7.8pt; text-align: center; padding: 0 1mm; vertical-align: 1px; }
.shot { text-align: center; margin: 1.5mm 0 1mm; break-inside: avoid; }
.shot img { border: 1px solid #b9c4cc; box-shadow: 0 .5mm 1.5mm rgba(0,0,0,.12); }
.scap { text-align: center; font-size: 8pt; color: #5c6e76; margin: .5mm 0 2.5mm; }
.uif { break-before: page; }
.uif.cont { break-before: auto; margin-top: 7mm; }
.uif h2 .id { display: inline-block; font-size: 8.5pt; color: #fff; background: #283593; border-radius: 1mm; padding: 0 1.6mm; margin-right: 2mm; vertical-align: 2px; }
.where { font-size: 8.6pt; color: #4a5d6a; margin: -1mm 0 1.5mm; }
.mt td:first-child { white-space: nowrap; text-align: center; }
.mt td { font-size: 8.3pt; }
.lg td { vertical-align: middle; }
.sw { display: inline-block; width: 12mm; height: 4.6mm; vertical-align: middle; border-radius: .6mm; }
.toc div { padding: .35mm 0 !important; font-size: 8.8pt; }
.map td, .map th { font-size: 8pt; padding: .7mm 1.4mm; }
'''

MMPX = 0.17  # 1 CSS px（画面）→ mm


def img(name, cap=None, maxw=180, scale=MMPX):
    w = min(maxw, MK[name]['w'] * scale)
    s = f'<div class="shot"><img src="{(PNG / (name + "_a.png")).as_uri()}" style="width:{w:.1f}mm"></div>'
    return s + (f'<div class="scap">{cap}</div>' if cap else '')


def mt(rows):
    return '<div class="mt">' + table(['記号', '項目', '種別', '画面での見え方・動き', '実装'], rows, ['', '', 'nw', '', ''], ['11mm', '30mm', '25mm', None, '38mm']) + '</div>'


F = []  # (id, title, where, html)


def fig(fid, title, where, body, cont=False):
    F.append((fid, title))
    return f'<div class="uif{" cont" if cont else ""}"><h2 id="{fid}"><span class="id">{fid}</span>{title}</h2><p class="where">{where}</p>{body}</div>'


B = []
# ------------------------------------------------------------------ 0
B.append('''<h1 class="nobreak" id="s0" style="break-before:page">0　この文書について</h1>
<h2 id="s0-1">目的</h2>
<p>自動計算の各項目（AC-01〜AC-27）が<b>どの画面のどこに出るか、どの欄を入力すると変わるか、どのボタンで書き込まれるか</b>を、実際の画面の図で示します。
計算の中身（式・丸め・材料不足のときの扱い）は「自動計算 項目説明書・実装仕様書」（DEV-03）にあります。本書は画面側から見た対応表で、DEV-03 と対で使います。</p>
<h2 id="s0-2">図の作り方</h2><ul>
<li>レビュー用デモ（<code>demo/cath-report-demo.html</code>、サンプルデータ入り）を、幅 1600 px の画面で開いて撮影しました。2026-12-03 時点のソースから作られたものです。</li>
<li>計算結果を見せるため、撮影前に一部の値をデモ上で入力・操作しています（IVUS の CSA とプラーク厚、MACE の受診日と血行再建、CTO と J-CTO の回答、出血・血栓リスクのチェック、Type「B1」の入力、各「算出」ボタン）。保存はしていません。</li>
<li>枠と記号は撮影後に描き足したものです。実際の画面には出ません。</li></ul>
<h2 id="s0-3">図の記号</h2>''' + '<div class="lg">' + table(['記号', '意味'], [
    [IN + '　<span class="sw" style="border:1.6px dashed #546e7a"></span>', '計算の<b>材料になる入力欄</b>（点線の枠）'],
    [OP + '　<span class="sw" style="border:2px solid #6d4c41"></span>', '計算を<b>実行するボタン</b>・表示を開くボタン'],
    [n(9, 'save') + '　<span class="sw" style="border:2px solid #e65100;background:#e6510018"></span>', '<b>数字は AC 番号</b>（例：9 ＝ AC-09）。枠の色は種別：' + '　'.join(tg(k) for k in KIND)],
], ['nw', ''], ['40mm', None]) + '</div>' + '''
<h2 id="s0-4">版</h2>
<p>1.0（2026-12-03）初版。あわせて DEV-03 を 1.1 に改訂し、ソースの見直しで見つかった 3 項目（AC-25 病変枝数・AC-26 Device の最終値・AC-27 Restudy の取込）を追加しました。</p>''')

# ------------------------------------------------------------------ 1 対応表
MAP = [
    ['UI-01', '一覧', '－', 'AC-03'],
    ['UI-02', 'カテ記録', '患者属性・検査情報', 'AC-03・04'],
    ['UI-03', 'カテ記録', '検査値・危険因子', 'AC-01・02・19'],
    ['UI-04', 'CAG/LVG', 'CAG（区域表）', 'AC-11'],
    ['UI-05', 'CAG/LVG', 'CAG（病変枝数）', 'AC-25'],
    ['UI-06', 'CAG/LVG', 'LVG', 'AC-09（AC-01 を使用）'],
    ['UI-07', 'Pressure/IVUS', 'Pressure Wire', 'AC-20'],
    ['UI-08', 'Pressure/IVUS', 'Lesion（IVUS）', 'AC-10'],
    ['UI-09', 'PCI', '基本', 'AC-05'],
    ['UI-10', 'PCI', '病変形態', 'AC-14（AC-12・13 の材料）'],
    ['UI-11', 'PCI', 'Device', 'AC-26'],
    ['UI-12', 'PCI', 'Bif/CTO', 'AC-15・16'],
    ['UI-13', 'PCI', 'J-PCI', 'AC-13・05'],
    ['UI-14', 'PCI', '出血・血栓リスク', 'AC-17・18'],
    ['UI-15', 'PCI', 'AMI', 'AC-05・06'],
    ['UI-16', 'PCI', 'AMI（STEMI 時間経過シート）', 'AC-06'],
    ['UI-17', 'PCPS', '－', 'AC-07（AC-06 と同じシート）'],
    ['UI-18', 'MACE', 'MACE n', 'AC-08'],
    ['UI-19', 'Restudy', '－', 'AC-27'],
    ['UI-20', 'サイドメニュー', '「入力中」→ 確定', 'AC-21・22'],
    ['UI-21', '集計', '－', 'AC-23'],
    ['UI-22', 'カンファレンス', 'Previous PCI', 'AC-24'],
    ['UI-23', '検査報告書（印刷プレビュー）', '－', 'AC-01・03・04・11・12・13・14'],
]
B.append('<h1 id="s1">1　画面と自動計算の対応</h1><h2 id="s1-1">図の一覧</h2><p>サイドメニューの順に並べています。AC-16（旧データの移行）は読み込み時に 1 度だけ働き、専用の表示はありません。移行先の欄を UI-12 に示します。</p>' +
         '<div class="map">' + table(['図', '画面（メニュー）', 'タブ・場所', '自動計算'], [[f'<a href="#{r[0]}" style="color:inherit">{r[0]}</a>'] + r[1:] for r in MAP], ['nw', 'nw', '', ''], ['14mm', '42mm', '50mm', None]) + '</div>')

AC = [
    ('01', 'BSA', 'view', 'UI-03・06・23'), ('02', 'BMI', 'view', 'UI-03'), ('03', '年齢', 'view', 'UI-01・02・23'),
    ('04', '手技時間', 'view', 'UI-02・23'), ('05', 'AMI の時間（D2B など）', 'view', 'UI-09・13・15・21'), ('06', 'STEMI／PCPS 時間経過シート', 'view', 'UI-15・16・17'),
    ('07', 'PCPS の時間', 'view', 'UI-17'), ('08', 'PCI 後経過日数', 'view', 'UI-18'), ('09', 'LVG の SV・EF・CO・Index', 'save', 'UI-06'),
    ('10', 'IVUS の派生値', 'save', 'UI-08'), ('11', 'JCS 狭窄度区分', 'view', 'UI-04・23'), ('12', '術後の残存狭窄', 'view', 'UI-10（材料）・23'),
    ('13', '病変成功の判定', 'sug', 'UI-13・20・23'), ('14', 'ACC/AHA Type の提案', 'sug', 'UI-10・20・23'), ('15', 'J-CTO スコア', 'sug', 'UI-12'),
    ('16', '閉塞期間の推定', 'mig', 'UI-12（移行先）'), ('17', 'J-HBR', 'abn', 'UI-14'), ('18', 'CREDO-Kyoto', 'abn', 'UI-14'),
    ('19', '検査値の基準範囲', 'abn', 'UI-03'), ('20', '圧指標', 'abn', 'UI-07'), ('21', '確定前の確認（空欄）', 'chk', 'UI-20'),
    ('22', '入力と自動判定の食い違い', 'chk', 'UI-20'), ('23', '集計', 'chk', 'UI-21'), ('24', '当院 PCI 歴', 'chk', 'UI-22'),
    ('25', '病変枝数', 'save', 'UI-05'), ('26', 'Device の最終値', 'save', 'UI-11'), ('27', 'Restudy の期間・前回狭窄度', 'save', 'UI-19'),
]
B.append('<h2 id="s1-2">AC 番号から引く</h2>' + '<div class="map">' + table(['AC', '項目', '種別', '図'], [[f'AC-{a}', b, tg(c), d] for a, b, c, d in AC], ['nw', '', 'nw', ''], ['14mm', None, '30mm', '52mm']) + '</div>')

# ------------------------------------------------------------------ 2 共通ルール
B.append('''<h1 id="s2">2　画面での表し方（共通のルール）</h1>
<h2 id="s2-1">5 つの見せ方</h2>''' + table(['見せ方', '画面での見え方', '部品・クラス', '使っている項目'], [
    ['計算値の表示', '灰色の読み取り専用の欄（背景 #eef1ef、枠 #c9d2cf、右寄せ）。入力が変わるとすぐ書き換わる。入力欄ではないので、カーソルは入らない', '<code>&lt;Calc&gt;</code>（form/fields.tsx）→ <code>span.calc</code>', 'AC-01〜05・07・08・17・18'],
    ['基準外・注意の色', '入力欄または計算値の欄をピンク（<code>--abn: #ffc9cf</code>）にする。計算値の欄は文字も赤（#a0001a）の太字', '<code>.inp.abn</code>／<code>.calc.abn</code>', 'AC-05（D2B &gt; 90 分）・17・18・19・20'],
    ['ボタンで算出して書き込む', 'ボタンを押すと、普通の入力欄に値が入る。<b>入った値は入力した値と見た目が同じ</b>で、未保存の変更（黄色の強調の対象）になる', '<code>app.form.set</code>／<code>setMany</code>', 'AC-09・10・15（手技全体）・25・26・27'],
    ['提案・判定', '入力欄の下や横に小さな緑の文字「提案 B2」「判定 Success」と、オレンジの「適用」ボタン。入力と違うときは赤字になり「入力と異なる」が付く。「適用」で入力欄へ写す', '<code>.suggest</code>／<code>.suggest-diff</code>／<code>.get-btn</code>', 'AC-13・14'],
    ['ダイアログ・別表示', '確定前の確認ダイアログ、時間経過シート（モーダル）、集計画面、検査報告書', '<code>app.confirm</code>／<code>Modal</code>', 'AC-06・21〜24'],
], ['nw', '', '', ''], ['30mm', None, '40mm', '34mm']) + '''
<h2 id="s2-2">メッセージ</h2>''' + table(['場面', '表示', '種類'], [
    ['LVG の算出で LVEDV・LVESV が空', '「LVEDV・LVESV を入力してください」', 'トースト（エラー）'],
    ['LVG の算出に成功', '「算出しました（BSA 1.86）」。BSA が空なら「BSA 未入力」（Index・CI は空のまま）', 'トースト'],
    ['IVUS の算出で何も計算できない', '「血管CSA・内腔CSA（偏心率は最大/最小プラーク厚）を入力してください」', 'トースト（エラー）'],
    ['Restudy の取込で前回 PCI が無い', '「前回のPCIレコードがありません」', 'トースト（エラー）'],
    ['検査値にマウスを乗せる', '「単位 基準 下限〜上限」（例：IU/L 基準 10〜40）', 'ツールチップ'],
    ['提案・判定にマウスを乗せる', 'ACC/AHA：提案の理由（「C：…」「B：…」の一覧）／病変成功：「術後の残存狭窄 25% 以下かつ TIMI 3」', 'ツールチップ'],
    ['JCS 区分の見出しにマウスを乗せる', '「JCS 標準（SEAMAT）の狭窄度区分。AHA 分類を区間の上限で対応付けて自動表示」', 'ツールチップ'],
], ['', '', 'nw'], ['48mm', None, '30mm']) + '''
<h2 id="s2-3">材料が足りないとき</h2>
<p>計算値の欄は<b>空欄</b>になるだけで、理由は出ません（例：UI-15 の「入電 − 病院着時間」は入電の時刻が空のため空欄）。J-CTO だけは「未回答 n 項目」と出ます（UI-12）。</p>''')

# ------------------------------------------------------------------ 3 画面別
F_HTML = []
F_HTML.append('<h1 id="s3">3　画面別の説明</h1>')
F_HTML.append(fig('UI-01', '一覧：年齢', 'メニュー「一覧」', img('list', '図 UI-01　一覧（先頭の 5 行）') + mt([
    [n(3, 'view'), 'AC-03 年齢', tg('view'), '「年齢」列。<b>施行日の時点</b>の満年齢', 'ReportList.tsx → <code>ageAt(birthDate, studyDate)</code>'],
]), cont=True))
F_HTML.append(fig('UI-02', 'カテ記録：年齢・手技時間', 'メニュー「カテ記録」の上部（患者属性）と左の「検査情報」', img('cath_exam', '図 UI-02　患者属性・検査情報') + mt([
    [IN, '施行日・生年月日・手技開始・終了', '入力', '年齢と手技時間の材料。開始・終了は時刻だけ（日付なし）', '<code>header.studyDate</code>・<code>patient.birthDate</code>・<code>exam.startTime/endTime</code>'],
    [n(3, 'view'), 'AC-03 年齢', tg('view'), '患者属性の「年齢」（灰色）。施行日の時点', 'PatientHeader.tsx → <code>ageAt</code>'],
    [n(4, 'view'), 'AC-04 手技時間', tg('view'), '「手技時間 110 分」。終了が開始より前なら日付をまたいだとみなし 24 時間を足す', 'ExamInfoPanel.tsx → <code>procedureMinutes</code>'],
])))
F_HTML.append(fig('UI-03', 'カテ記録：BSA・BMI・検査値の基準外', 'メニュー「カテ記録」右の「入院時(カテ時)」→「検査値・危険因子」', img('cath_labs', '図 UI-03　検査値・危険因子（上部）', scale=0.21) + mt([
    [IN, '身長・体重・GFR', '入力', '身長・体重は BSA・BMI の材料。GFR は手入力（Cr から計算しない）', '<code>cathRecord.body.*</code>・<code>labs.*</code>'],
    [n(1, 'view'), 'AC-01 BSA', tg('view'), '灰色の欄「1.86 m²」。LVG（UI-06）の Index の分母にも使う', 'LabsPanel.tsx → <code>bsa</code>'],
    [n(2, 'view'), 'AC-02 BMI', tg('view'), '灰色の欄「34」（単位なし）', 'LabsPanel.tsx → <code>bmi</code>'],
    [n(19, 'abn'), 'AC-19 検査値の基準外', tg('abn'), '基準範囲の外の値の入力欄をピンクにする（図では AST・LDH・Cr・HbA1c に枠。ALT・GFR・BNP・CRP も同じピンク）。高い・低いの区別は無い。範囲はマウスを乗せると出る', 'LabsPanel.tsx の <code>LabF</code> → <code>isAbnormal</code>'],
])))
F_HTML.append(fig('UI-04', 'CAG：JCS 狭窄度区分', 'メニュー「CAG/LVG」→「CAG」の区域表', img('cag', '図 UI-04　CAG 区域表', scale=0.24) + mt([
    [IN, '各セグメントの狭窄度（AHA 分類）', '入力', 'Normal〜100(%) のラジオ。ピンクの列（75〜100）は有意狭窄の目印（色は固定）', '<code>cag.segments.*.stenosis</code>'],
    [n(11, 'view'), 'AC-11 JCS 区分', tg('view'), '右端の「JCS区分」列。AHA 分類を区間の上限で JCS 区分に対応付ける（90 → 70-89%、99 → 90-99%）。<b>Normal・Irregular は「0%」</b>と出る', 'CagTab.tsx → <code>jcsBand(sten)</code>（<code>td.jcs-c</code>）'],
])))
F_HTML.append(fig('UI-05', 'CAG：病変枝数（所見から算出）', 'メニュー「CAG/LVG」→「CAG」の右側、「病変枝数」の枠', img('cag_vessel', '図 UI-05　病変枝数の枠（「所見から算出」を押した後）', scale=0.34) + mt([
    [OP, '「所見から算出」', '操作', '押すと区域表の狭窄度から病変枝数と LMT・LAD・LCX・RCA のチェックを書き込む', 'CagTab.tsx <code>deriveVessels</code>'],
    [n(25, 'save'), 'AC-25 病変枝数', tg('save'), '「病変枝数 2」と 4 本のチェック。図は #6 100%・#13 90% → LAD・LCX → 2 枝。普通の入力欄なので手で直せる', '<code>cag.lesions.count</code>・<code>.LMT/.LAD/.LCX/.RCA</code>'],
])))
F_HTML.append(fig('UI-06', 'LVG：SV・EF・CO・Index', 'メニュー「CAG/LVG」→「LVG」', img('lvg', '図 UI-06　左室造影（「SV・EF・Index 算出」を押した後）', scale=0.2) + mt([
    [IN, 'LVEDV・LVESV・HR', '入力', 'HR が空ならカテ記録の血行動態の HR を使う。BSA はカテ記録（UI-03）から', '<code>cagLvg.lvg.values.*</code>'],
    [OP, '「SV・EF・Index 算出」', '操作', '押したときだけ計算し、結果をトーストで知らせる', 'LvgTab.tsx <code>calc</code> → <code>lvgDerived</code>'],
    [n(9, 'save'), 'AC-09 LVSV・LVEF・CO・CI・各 Index', tg('save'), '普通の入力欄に書き込まれる（図の薄いオレンジは本書の枠で、実際の色ではない）。<b>LVEDV などを後で直しても書き直されない</b>', '<code>form.setMany</code>'],
]), cont=True))
F_HTML.append(fig('UI-07', 'Pressure Wire：圧指標の色', 'メニュー「Pressure/IVUS」→「Pressure Wire」', img('pressure', '図 UI-07　Pressure Wire（上部）', scale=0.21) + mt([
    [n(20, 'abn'), 'AC-20 圧指標', tg('abn'), '入力した値が目安以下なら欄をピンクにする：FFR・FFR angio ≤ 0.80、Baseline Pd/Pa・iFR・RFR・DFR・dPR ≤ 0.89。表の下に目安を注記。図は病変 1（LCX#13）が陽性、病変 2 は陰性', 'PressureIvusScreen.tsx の <code>ffrFlag</code>・<code>nhprFlag</code>（テストなし）'],
])))
F_HTML.append(fig('UI-08', 'IVUS：プラーク CSA・面積率・偏心率', 'メニュー「Pressure/IVUS」→「Lesion n」', img('ivus', '図 UI-08　IVUS（Pre の 3 部位に値を入れて算出した後）', scale=0.2) + mt([
    [IN, '内腔CSA・血管CSA・最大／最小プラーク厚', '入力', 'Pre・Post × 病変部位・Proximal・Distal の 6 列', '<code>pressureIvus.lesions.n.{pre,post}.*</code>'],
    [OP, '「* 派生値を算出」', '操作', '表の下のボタン。6 列すべてを計算する', 'PressureIvusScreen.tsx <code>IvusLesionTab.calc</code> → <code>ivusDerived</code>'],
    [n(10, 'save'), 'AC-10 プラークCSA＊・プラーク面積率＊・偏心率＊', tg('save'), '見出しに「＊」が付いた 3 行に書き込む（例：血管 12.5・内腔 4.1 → 8.4・67.2%、厚さ 1.3／0.4 → 0.69）。手で直せる。元の値を直しても書き直されない', '<code>form.setMany</code>'],
])))
F_HTML.append(fig('UI-09', 'PCI 基本：Door to Balloon Time', 'メニュー「PCI」→「基本」の上部', img('pci_basic', '図 UI-09　PCI 基本（上部）') + mt([
    [n(5, 'view'), 'AC-05 D2B', tg('view'), '「Door to Balloon Time 53 min」。AMI タブ（UI-15）の時刻から計算。<b>90 分を超えても色は付かない</b>（AMI タブだけ赤）', 'BasicTab.tsx → <code>amiTimes(ami).d2b</code>'],
]), cont=True))
F_HTML.append(fig('UI-10', 'PCI 病変形態：ACC/AHA Type の提案', 'メニュー「PCI」→「病変形態」', img('morph', '図 UI-10　病変形態（Type に「B1」と入力した状態）', scale=0.24) + mt([
    [IN, 'Eccentricity〜Length（形態）', '入力', 'ACC/AHA の材料。CTO は J-CTO（UI-12）の表示条件にもなる', '<code>pci.lesions.n.morph.*</code>'],
    [n(14, 'sug'), 'AC-14 ACC/AHA 提案', tg('sug'), 'Type 欄の下に「提案 B2」と「適用」。入力（B1）と違うので赤字で「入力と異なる」。理由はマウスを乗せると出る', 'LesionTabs.tsx <code>TypeCell</code> → <code>accAhaSuggest</code>'],
    [IN, 'Pre／Post Ref・%・MLD', '入力', '術後の % は AC-12（残存狭窄）の材料で、AC-13（UI-13）の判定に使う。「取得」は Pressure/IVUS の QCA を写すボタン（計算ではない）', '<code>lesions.n.pre/post</code>'],
])))
F_HTML.append(fig('UI-11', 'PCI Device：最終 Balloon 径・総 Stent 長・MaxPress', 'メニュー「PCI」→「Device」', img('device_final', '図 UI-11　Device（「算出」を押した後）', scale=0.26) + mt([
    [IN, 'Device n の種類・サイズ・長さ・圧', '入力', '種類（カテゴリ）で Balloon 系とステントを分ける', '<code>lesions.n.device.items[]</code>'],
    [OP, '「算出」', '操作', '最終 Balloon 径の行のオレンジのボタン（title「入力した Device から算出」）', 'LesionTabs.tsx <code>deriveFinal</code>'],
    [n(26, 'save'), 'AC-26 最終値', tg('save'), '3 つの欄に書き込む。図：Balloon 系（NC Balloon 4.5）の最大径 4.5、ステント長の合計 18、全 Device の最大圧 16', '<code>lesions.n.device.final.*</code>'],
])))
F_HTML.append(fig('UI-12', 'PCI Bif/CTO：J-CTO スコア・閉塞期間', 'メニュー「PCI」→「Bif/CTO」の &lt;CTO&gt; 部分（病変形態で CTO＝Yes のとき）', img('cto', '図 UI-12　CTO（J-CTO の 5 項目に回答し、「病変の最大値を反映」を押した後）', scale=0.24) + mt([
    [IN, 'J-CTO の 5 項目', '入力', 'Yes／No。1 つでも未回答ならスコアは出ず「未回答 n 項目」', '<code>lesions.n.cto.jcto.*</code>'],
    [n(15, 'sug'), 'AC-15 J-CTO（病変）', tg('sug'), '「3 点（very difficult）」。0 easy／1 intermediate／2 difficult／3 以上 very difficult。CTO 以外の病変は「CTO 以外」', 'LesionTabs.tsx <code>JctoCell</code> → <code>jctoScore</code>'],
    [OP, '「病変の最大値を反映」', '操作', 'スコアのある病変が無いときは押せない', '<code>CtoScoreAll</code>'],
    [n(15, 'save'), 'AC-15 CTO Score（手技全体）', tg('save'), '病変ごとのスコアの最大値を書き込む（旧項目）', '<code>pci.ctoScore</code>'],
    [n(16, 'mig'), 'AC-16 閉塞期間', tg('mig'), '選択肢の欄。旧データの「Age of Occlusion」から読み込み時に 1 度だけ推定して入る。画面上の表示は通常の入力と同じ', '<code>lesions.n.cto.duration</code>（normalizeReport）'],
])))
F_HTML.append(fig('UI-13', 'PCI J-PCI：病変成功の判定・D2B', 'メニュー「PCI」→「J-PCI」の「＜PCI病変情報＞」と「＜患者背景＞」', img('jpci_les', '図 UI-13a　PCI 病変情報', scale=0.2) + img('jpci_d2b', '図 UI-13b　患者背景の D2B', scale=0.24) + mt([
    [IN, '病変性状', '入力（別タブ）', '病変形態・Device タブの内容を表示しているだけ。術後 % と TIMI Post が判定の材料', 'JpciTab.tsx'],
    [n(13, 'sug'), 'AC-13 病変成功', tg('sug'), '成否の右に「判定 Success」。術後の残存狭窄 ≤ 25% かつ TIMI 3 で Success。入力と違えば赤字と「適用」', '<code>SuccessCell</code> → <code>lesionSuccessSuggest</code>'],
    [n(5, 'view'), 'AC-05 D2B', tg('view'), '「Door to balloon Time 53 min」と注記「ST上昇型AMIのみ（AMIタブより自動算出）」。<b>色は付かない</b>。STEMI 以外でも時刻があれば出る', '<code>amiTimes(pci.ami).d2b</code>'],
])))
F_HTML.append(fig('UI-14', 'PCI 出血・血栓リスク：J-HBR・CREDO-Kyoto', 'メニュー「PCI」→「出血・血栓リスク」', img('risk', '図 UI-14　出血・血栓リスク（副次 2 項目、CREDO 4 項目にチェックした状態）') + mt([
    [IN, '主要・副次項目、CREDO 8 項目', '入力', 'チェックボックス。CREDO は各行の右に点数', '<code>pci.risk.hbrMajor/hbrMinor/credo</code>'],
    [n(17, 'abn'), 'AC-17 J-HBR', tg('abn'), '「High Bleeding Risk: HBR」。主要 1 つ以上または副次 2 つ以上で HBR → 欄が赤。該当なしは空', 'BleedingRiskTab.tsx → <code>judgeHbr</code>'],
    [n(18, 'abn'), 'AC-18 CREDO-Kyoto', tg('abn'), '「血栓リスクスコア: 6 点（高リスク）」。4 点以上で赤。チェックが無ければ空', '<code>credoScore</code>'],
])))
F_HTML.append(fig('UI-15', 'PCI AMI：時間の計算', 'メニュー「PCI」→「AMI」', img('ami', '図 UI-15　AMI タブ') + mt([
    [IN, '発症〜最初の device 使用の各日時', '入力', '日付と時刻の 2 つの欄。7 時点', '<code>pci.ami.*</code>'],
    [n(5, 'view'), 'AC-05 時間（4 つ）', tg('view'), '「入電 − 病院着」「Onset to balloon」「病院着 − カテ室入室」は灰色の欄に「h:mm (n分)」。材料が無いと空欄', 'AmiTab.tsx → <code>amiTimes</code>・<code>fmtMinutes</code>'],
    [n(5, 'abn'), 'AC-05 Door to balloon', tg('abn'), '90 分を超えると欄が赤（図は 53 分なので色なし）。色が付くのはこのタブだけ', '<code>className="abn"</code>'],
    [OP, '「STEMI時間経過シート」', '操作', 'UI-16 のシートを開く', '<code>TimelineSheet</code>'],
])))
F_HTML.append(fig('UI-16', 'STEMI 時間経過シート', '「AMI」タブの右上のボタンで開くモーダル。PCPS 画面にも同じ部品の「PCPS時間経過シート」がある', img('ami_sheet', '図 UI-16　STEMI 時間経過シート', scale=0.22) + mt([
    [n(6, 'view'), 'AC-06 時間経過シート', tg('view'), '日付と時刻のある時点を、経過時間の比率で線上に並べる（2 時点未満なら「日付・時刻を2つ以上入力してください」）。表には各時点の日時と<b>直前の時点からの経過</b>を出す（直前が空なら空欄）。「印刷」はブラウザの印刷を呼ぶ', 'AmiTab.tsx <code>TimelineSheet</code>'],
]), cont=True))
F_HTML.append(fig('UI-17', 'PCPS：PCPS 開始までの時間', 'メニュー「PCPS」', img('pcps', '図 UI-17　PCPS（上部）') + mt([
    [IN, '心停止・病院着・カテ室入室・PCPS 開始', '入力', '計算に使う 4 時点（ほかの時点はシートにだけ出る）', '<code>pcps.*</code>'],
    [n(7, 'view'), 'AC-07 時間（3 つ）', tg('view'), '「心停止 − PCPS開始時間」など 3 つ。「h:mm (n分)」。色の基準は無い', 'PcpsScreen.tsx → <code>diffMinutes</code>・<code>fmtMinutes</code>'],
    [OP, '「PCPS時間経過シート」', '操作', 'UI-16 と同じ形のシートを開く', '<code>TimelineSheet</code>'],
])))
F_HTML.append(fig('UI-18', 'MACE：PCI 後経過日数', 'メニュー「MACE」→「MACE n」', img('mace', '図 UI-18　MACE（受診日と血行再建の日付を入れた状態）') + mt([
    [IN, 'PCI 行った日付・各イベントの日付', '入力', '', '<code>mace[n].pciDate</code> ほか'],
    [OP, '「施行日を反映」', '操作', 'PCI 行った日付が空の MACE に施行日を写す（計算ではない）', 'MaceScreen.tsx'],
    [n(8, 'view'), 'AC-08 PCI 後経過日数', tg('view'), 'すべての日付の横にある灰色の欄（図では値のある 2 つに枠：受診日 23 日、血行再建 20 日）。日付が PCI より前なら<b>負の数</b>がそのまま出る', '<code>Days</code> → <code>diffDays</code>'],
])))
F_HTML.append(fig('UI-19', 'Restudy：前回 PCI 病変の取込', 'メニュー「Restudy」', img('restudy', '図 UI-19　Restudy（「前回PCI病変を取込」を押した後）') + mt([
    [OP, '「前回PCI病変を取込（日付）」', '操作', 'ボタンに取込元の施行日が出る。前回 PCI が無いとエラーのトースト', 'RestudyScreen.tsx <code>importPrev</code>'],
    [n(27, 'save'), 'AC-27 期間・前回 Post(%)', tg('save'), '「前回PCIからの期間」（月）と、病変ごとの「前回Post(%)」・病変名を書き込む。図は 15 日差のため「0 ヶ月」', '<code>restudy.interval</code>・<code>restudy.lesions[].prevPct</code>'],
])))
F_HTML.append(fig('UI-20', '確定前の確認', 'サイドメニューの状態ボタン「入力中」を押したとき（確定の権限がある医師・管理者）', img('confirm', '図 UI-20　確定前の確認ダイアログ', scale=0.3) + mt([
    [n(21, 'chk'), 'AC-21 未入力', tg('chk'), '必須の空欄を一覧にする（図は 3 件）', 'SideNav.tsx → <code>confirmWarnings</code>'],
    [n(22, 'chk'), 'AC-22 食い違い', tg('chk'), '「PCI 病変 #5：Type「B1」が自動提案「B2」と異なる」（UI-10 の状態）。成否と判定の違いも出る', '<code>confirmMismatches</code>'],
    ['', '確定のしかた', '－', '警告だけで止めない。「このまま確定する」で確定。一覧の項目から入力欄へは移動できない', '<code>app.confirm</code>'],
])))
F_HTML.append(fig('UI-21', '集計', 'メニュー「集計」。一覧の絞り込み条件で集計', img('stats', '図 UI-21　集計（上部）') + mt([
    [n(23, 'chk'), 'AC-23 KPI・グラフ', tg('chk'), '上段に 8 つの数字、下に月別・疾病別・検査項目別の棒グラフ。枠は計算規則に注意が要る「病変成功率」と「D2B中央値」（偶数件は上側の値）。件数 n は表示されない', 'StatsScreen.tsx（<code>useMemo</code>）'],
])))
F_HTML.append(fig('UI-22', 'カンファレンス：当院 PCI 歴', 'メニュー「カンファレンス」→「Previous PCI」（図は 2026/11/17 の検査）', img('conf_prev', '図 UI-22　当院PCI歴（自動）') + mt([
    [n(24, 'chk'), 'AC-24 当院 PCI 歴', tg('chk'), '同じ患者のほかのレポートから PCI 病変を 1 行ずつ：施行日・病変・デバイス・結果（Pre% → Post%）。読み取り専用。下の「他院PCI歴」は手入力', 'ConferenceScreen.tsx <code>PrevPciTab</code>'],
]), cont=True))
F_HTML.append(fig('UI-23', '検査報告書', '上部の「🖨 検査報告書」で開く印刷プレビュー（2026/11/08 の AMI 症例）', img('print', '図 UI-23　検査報告書', scale=0.17) + mt([
    [n(1, 'view'), 'AC-01 BSA', tg('view'), '「身長・体重」に「BSA 1.86m²」', 'ReportPrint.tsx'],
    [n(3, 'view'), 'AC-03 年齢', tg('view'), '「性別・年齢」。施行日の時点', '<code>ageAt</code>'],
    [n(4, 'view'), 'AC-04 手技時間', tg('view'), '「03:15〜05:05（110分）」', '<code>procedureMinutes</code>'],
    [n(11, 'view'), 'AC-11 JCS 区分', tg('view'), '所見の表の「JCS 区分」列。PCI 病変の小さい字（術前 → 術後）にも出る', '<code>jcsBand</code>'],
    [n(12, 'view'), 'AC-12 残存狭窄', tg('view'), '「99% → 10%」の術後の値（術後の % が空なら手技サマリーの Post）', '<code>postStenosis</code>'],
    [n(14, 'sug'), 'AC-14 Type', tg('sug'), 'Type が空のときだけ「（提案 B2）」と出す', '<code>accAhaSuggest</code>'],
    [n(13, 'sug'), 'AC-13 成否', tg('sug'), '成否が空のときだけ「（判定 Success）」と出す', '<code>lesionSuccessSuggest</code>'],
])))
B.extend(F_HTML)

# ------------------------------------------------------------------ 4 課題
B.append('''<h1 id="s4">4　画面から見た課題と改善の提案</h1>
<p>DEV-03 の課題（計算の中身）に対し、ここでは画面の見せ方の課題をまとめます。</p>''' + table(['#', '図', '現状', '提案', '優先'], [
    ['1', 'UI-05・06・08・11・12・19', 'ボタンで算出した値（AC-09・10・15・25〜27）は普通の入力欄と見分けがつかない。元の値を直しても古い値のまま', '算出した欄に小さな「算」の印を付け、元の値が変わったら「再算出してください」と出す。または表示のみにして保存しない', '高'],
    ['2', 'UI-09・13・15', 'D2B が 90 分を超えたときの赤は AMI タブだけ。基本・J-PCI では色が付かない', '<code>Calc</code> に同じ <code>abn</code> 条件を渡し、3 か所で揃える', '中'],
    ['3', 'UI-03・07', '検査値の基準外と圧指標の虚血陽性の目安が同じピンク。検査値は高い・低いの区別が無く、範囲はマウスを乗せないと見えない（タッチ端末では見えない）', '検査値は ↑ ↓ を付ける。圧指標は別の色（例：薄い紫）と凡例にする', '中'],
    ['4', 'UI-04', 'Normal・Irregular の JCS 区分が「0%」と出る', '「－」または「&lt;25%」と出す（JCS 区分の定義に合わせる）', '低'],
    ['5', 'UI-15・17・18', '材料が足りない計算値は空欄で、理由が分からない。MACE の経過日数は負の数も出る', '空欄の欄にマウスを乗せると「入電の時刻が未入力」などを出す。負の日数は赤にして日付の誤りを知らせる', '低'],
    ['6', 'UI-20', '確定前の確認の一覧から、その入力欄へ移動できない', '各行をリンクにして該当の画面・タブを開き、欄を強調する', '中'],
    ['7', 'UI-21', 'D2B 中央値・病変成功率の母数（件数）が出ない', 'KPI の下に「n＝◯件」を出す', '低'],
    ['8', 'UI-10・13', '「提案」「判定」の文字が小さい（10.5 px）。「適用」も小さい', '文字を 12 px 程度に上げ、食い違いのときは欄の枠も赤にする（UI 改善提案書と同じ方針）', '低'],
    ['9', 'UI-19', 'Restudy の期間は 30.4 日を 1 か月として四捨五入するため、15 日未満は「0 ヶ月」', '日数も併記する、または「1 か月未満」と出す', '低'],
], ['c', 'nw', '', '', 'c'], ['8mm', '24mm', None, None, '11mm']))

body = '\n'.join(B)
cov = cover('自動計算項目<br>関連画面 UI 説明書', '開発者・アプリ設計者の視点', 'DEV-04', [
    ('対象', '心カテーテルレポートシステム（frontend）の自動計算 27 項目（AC-01〜AC-27）と、それが表示される 23 画面'),
    ('読者', '開発・保守の担当者、アプリ設計者、画面のテスト担当'),
    ('関連資料', '自動計算 項目説明書・実装仕様書（DEV-03）、自動計算の項目とロジック（全体図・A3、DV-AC）、UI 改善提案書'),
    ('もとにしたもの', '2026-12-03 時点のソースとレビュー用デモの画面'),
])
print(build('自動計算_関連画面UI説明書_A4縦', '自動計算項目 関連画面 UI 説明書', cov, body))
