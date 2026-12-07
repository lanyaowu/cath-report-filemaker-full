"""DV-ACUI 自動計算の関連画面 UI 仕様（A3 横・1 枚）"""
import json, pathlib
import common
from common import page, to_pdf

common.DATE = '2026-12-03'
_T = pathlib.Path(__file__).resolve().parent.parent
PNG = next(p for p in [_T / 'devdoc' / 'png_ui', _T / 'dev' / 'png_ui'] if p.exists())  # PC：tools/devdoc/png_ui
MK = json.loads((PNG / 'marks.json').read_text(encoding='utf-8'))

K = {
    'view': ('表示のみ', '#1565c0'), 'save': ('算出→保存', '#e65100'), 'sug': ('提案・判定', '#2e7d32'),
    'abn': ('基準外の色', '#c62828'), 'chk': ('確認・集計', '#6a1b9a'), 'mig': ('読込時の移行', '#546e7a'),
}


def tag(k):
    n, c = K[k]
    return f'<span class="tag" style="background:{c}">{n}</span>'


def bd(t, c):
    return f'<span class="bd" style="background:{c}">{t}</span>'


def ac(n, k):
    return bd(str(n), K[k][1])


IN = bd('入', '#546e7a')
OP = bd('操', '#6d4c41')


def card(fid, title, acs, imgs, notes, maxw=None):
    im = ''.join(f'<img src="{(PNG / (n + "_a.png")).as_uri()}" style="{"max-width:%dmm;" % maxw if maxw else ""}">' for n in imgs)
    return (f'<div class="cd"><div class="ch"><span class="id">{fid}</span><span class="tt">{title}</span><span class="acs">{"".join(ac(n, k) for n, k in acs)}</span></div>'
            f'<div class="im">{im}</div><ul>{"".join(f"<li>{x}</li>" for x in notes)}</ul></div>')


COLS = [
    ('一覧・カテ記録・CAG', [
        card('UI-01', '一覧', [(3, 'view')], ['list'], ['年齢列＝<b>施行日時点</b>の満年齢 <code>ageAt</code>']),
        card('UI-02', 'カテ記録：患者属性・検査情報', [(3, 'view'), (4, 'view')], ['cath_exam'],
             ['手技時間＝終了−開始（分）。終了＜開始なら +24h <code>procedureMinutes</code>']),
        card('UI-03', 'カテ記録：検査値・危険因子', [(1, 'view'), (2, 'view'), (19, 'abn')], ['cath_labs'],
             ['BSA・BMI は灰色の計算欄（保存しない）', '基準外の検査値は欄がピンク。範囲は title のみ・高低の区別なし', 'GFR は手入力（Cr から計算しない）']),
        card('UI-04', 'CAG：区域表', [(11, 'view')], ['cag'],
             ['JCS 区分列＝AHA 分類を区間の上限で対応（90→70-89%）<code>jcsBand</code>', 'Normal・Irregular は「0%」と出る'], maxw=40),
        card('UI-05', 'CAG：病変枝数', [(25, 'save')], ['cag_vessel'],
             ['「所見から算出」→ 枝数と LMT/LAD/LCX/RCA を書込（LMT≥50% は 2 枝）'], maxw=40),
    ]),
    ('LVG・Pressure/IVUS・PCI 基本', [
        card('UI-06', 'LVG', [(9, 'save')], ['lvg'],
             ['「SV・EF・Index 算出」→ SV・EF・CO・CI・各 Index を入力欄に書込。元の値を直しても<b>古いまま</b>']),
        card('UI-07', 'Pressure Wire', [(20, 'abn')], ['pressure'],
             ['FFR・FFR angio ≤0.80、Pd/Pa・iFR・RFR・DFR・dPR ≤0.89 で欄がピンク（画面内の関数・テストなし）']),
        card('UI-08', 'IVUS', [(10, 'save')], ['ivus'],
             ['「派生値を算出」→ プラーク CSA＊・面積率＊・偏心率＊ を 6 列に書込 <code>ivusDerived</code>']),
        card('UI-09', 'PCI 基本', [(5, 'view')], ['pci_basic'], ['Door to Balloon Time（分）。<b>色なし</b>']),
        card('UI-10', 'PCI 病変形態', [(14, 'sug')], ['morph'],
             ['Type 欄の下に「提案 B2」と「適用」。入力と違えば赤字「入力と異なる」<code>accAhaSuggest</code>', 'Post % は残存狭窄（AC-12）の材料'], maxw=46),
    ]),
    ('PCI（Device・CTO・J-PCI・リスク）', [
        card('UI-11', 'PCI Device', [(26, 'save')], ['device_final'],
             ['「算出」→ Balloon 系の最大径・ステント長の合計・最大圧を書込。該当なしは<b>空で上書き</b>'], maxw=48),
        card('UI-12', 'PCI Bif/CTO', [(15, 'sug'), (16, 'mig')], ['cto'],
             ['J-CTO 5 項目 → 「n 点（難易度）」。未回答は「未回答 n 項目」', '「病変の最大値を反映」→ 手技全体の CTO Score を書込', '閉塞期間＝旧データから読込時に推定']),
        card('UI-13', 'PCI J-PCI', [(13, 'sug'), (5, 'view')], ['jpci_les', 'jpci_d2b'],
             ['成否の右に「判定 Success」（残存 ≤25% かつ TIMI 3）と「適用」', 'D2B は色なし']),
        card('UI-14', 'PCI 出血・血栓リスク', [(17, 'abn'), (18, 'abn')], ['risk'],
             ['J-HBR：主要 ≥1 または副次 ≥2 で「HBR」（赤）', 'CREDO-Kyoto：≤1 低・2〜3 中・≥4 高（赤）']),
    ]),
    ('AMI・PCPS・MACE・Restudy', [
        card('UI-15', 'PCI AMI', [(5, 'view'), (6, 'view')], ['ami'],
             ['4 つの時間を「h:mm (n分)」で表示 <code>amiTimes</code>', '<b>D2B &gt; 90 分は赤（このタブだけ）</b>', '材料不足は空欄（理由は出ない）']),
        card('UI-16', 'STEMI 時間経過シート', [(6, 'view')], ['ami_sheet'],
             ['時点を経過時間の比率で線上に配置。表に直前の時点からの経過。2 時点未満は案内文']),
        card('UI-17', 'PCPS', [(7, 'view')], ['pcps'],
             ['心停止・病院着・カテ室入室 → PCPS 開始の 3 つの時間。色の基準なし']),
        card('UI-18', 'MACE', [(8, 'view')], ['mace'],
             ['各日付の横に PCI 後経過日数 <code>diffDays</code>。PCI より前の日付は<b>負の数</b>']),
        card('UI-19', 'Restudy', [(27, 'save')], ['restudy'],
             ['「前回PCI病変を取込」→ 期間（日数÷30.4 を四捨五入、15 日は 0 ヶ月）と前回 Post% を書込']),
    ]),
    ('確定・集計・カンファレンス・報告書', [
        card('UI-20', '確定前の確認', [(21, 'chk'), (22, 'chk')], ['confirm'],
             ['「入力中」→ 未入力の一覧と、Type・成否が自動判定と違う病変の一覧', '警告のみ。一覧から欄へは移動できない'], maxw=38),
        card('UI-21', '集計', [(23, 'chk')], ['stats'],
             ['KPI 8 つと月別・疾病別グラフ。D2B 中央値は偶数件で上側の値。件数 n は出ない']),
        card('UI-22', 'カンファレンス Previous PCI', [(24, 'chk')], ['conf_prev'],
             ['同じ患者のほかのレポートから PCI 病変を自動で一覧（読み取り専用）']),
        card('UI-23', '検査報告書', [(1, 'view'), (3, 'view'), (4, 'view'), (11, 'view'), (12, 'view'), (13, 'sug'), (14, 'sug')], ['print'],
             ['Type・成否が<b>空のときだけ</b>「（提案 B2）」「（判定 Success）」と印刷'], maxw=40),
    ]),
]

main = ''.join(f'<div class="col"><div class="cg">{t}</div>{"".join(cs)}</div>' for t, cs in COLS)

AC = [('01', 'BSA', 'view', '03・06・23'), ('02', 'BMI', 'view', '03'), ('03', '年齢', 'view', '01・02・23'), ('04', '手技時間', 'view', '02・23'),
      ('05', 'AMI の時間・D2B', 'view', '09・13・15・21'), ('06', '時間経過シート', 'view', '15〜17'), ('07', 'PCPS の時間', 'view', '17'),
      ('08', 'PCI 後経過日数', 'view', '18'), ('09', 'LVG 算出', 'save', '06'), ('10', 'IVUS 派生値', 'save', '08'), ('11', 'JCS 区分', 'view', '04・23'),
      ('12', '残存狭窄', 'view', '10・23'), ('13', '病変成功', 'sug', '13・20・23'), ('14', 'ACC/AHA', 'sug', '10・20・23'), ('15', 'J-CTO', 'sug', '12'),
      ('16', '閉塞期間', 'mig', '12'), ('17', 'J-HBR', 'abn', '14'), ('18', 'CREDO', 'abn', '14'), ('19', '検査値の基準外', 'abn', '03'),
      ('20', '圧指標', 'abn', '07'), ('21', '未入力', 'chk', '20'), ('22', '食い違い', 'chk', '20'), ('23', '集計', 'chk', '21'),
      ('24', '当院 PCI 歴', 'chk', '22'), ('25', '病変枝数', 'save', '05'), ('26', 'Device 最終値', 'save', '11'), ('27', 'Restudy 取込', 'save', '19')]
acitems = ''.join(f'<div class="ai">{ac(int(a), k)}<span class="an">{n}</span><span class="au">UI-{u}</span></div>' for a, n, k, u in AC)

side = f'''
<div class="box"><h3>図の見方</h3><ul class="lg2">
<li>{IN} <span class="dash"></span> 計算の材料になる入力欄（点線の枠）</li>
<li>{OP} ボタン（計算する・シートを開く）</li>
<li>{ac(9, 'save')} 数字は <b>AC 番号</b>、枠の色は種別</li>
<li>{"".join(tag(k) for k in K)}</li></ul>
<p class="muted">デモ（1600px 幅）を撮影し枠を描き足した。結果を見せるため一部の値をデモ上で入力・操作（保存なし）。</p></div>
<div class="box"><h3>5 つの見せ方</h3><ul class="lg2">
<li>{tag('view')} 灰色の読み取り専用欄（#eef1ef・右寄せ）。入力が変わると即時に再計算 <code>&lt;Calc&gt;</code></li>
<li>{tag('abn')} 欄をピンク（#ffc9cf）。計算欄は文字も赤の太字 <code>.abn</code></li>
<li>{tag('save')} ボタンで計算し普通の入力欄に書込。<b>手入力と見分けがつかない</b> <code>setMany</code></li>
<li>{tag('sug')} 緑の「提案／判定」＋「適用」。違えば赤字「入力と異なる」 <code>.suggest</code></li>
<li>{tag('chk')} 確認ダイアログ・集計画面・自動の一覧・報告書</li></ul></div>
<div class="box"><h3>AC 番号 → 図</h3><div class="acg">{acitems}</div></div>
<div class="box"><h3>メッセージ・材料不足</h3><ul>
<li>計算欄は材料が足りないと<b>空欄</b>（理由は出ない）。J-CTO だけ「未回答 n 項目」</li>
<li>トースト：LVG「LVEDV・LVESV を入力してください」／IVUS「血管CSA・内腔CSA…を入力してください」／Restudy「前回のPCIレコードがありません」</li>
<li>ツールチップ：検査値の単位・基準範囲、ACC/AHA の提案の理由、病変成功の基準、JCS 区分の説明</li></ul></div>
<div class="box warn"><h3>画面の課題（主なもの）</h3><ol>
<li>算出→保存の値に印が無く、古くなっても分からない → 「算」の印と再算出の案内</li>
<li>D2B の赤は AMI タブだけ → 基本・J-PCI もそろえる</li>
<li>検査値の基準外と圧指標の目安が同じピンク → ↑↓・別の色と凡例</li>
<li>確定前の確認から入力欄へ移れない → 行をリンクに</li>
<li>JCS「0%」、負の経過日数、Restudy「0 ヶ月」 → 表示を見直す</li></ol></div>'''

body = f'<div class="wrap"><div class="main">{main}</div><div class="side">{side}</div></div>'
css = '''
.wrap { display: grid; grid-template-columns: 1fr 86mm; gap: 4mm; height: 100%; }
.main { display: grid; grid-template-columns: repeat(5, 1fr); gap: 2.6mm; min-height: 0; }
.col { display: flex; flex-direction: column; gap: 1.8mm; min-height: 0; }
.cg { background: #283593; color: #fff; font-size: 8.6pt; font-weight: 700; border-radius: 1.4mm; padding: .9mm 2mm; flex-shrink: 0; }
.cd { border: 1.1px solid #c9cfe0; border-radius: 1.8mm; background: #fff; padding: 1.2mm 1.6mm 1.1mm; flex-shrink: 0; }
.ch { display: flex; align-items: center; gap: 1.2mm; flex-wrap: wrap; margin-bottom: .8mm; }
.ch .id { font-size: 7pt; font-weight: 700; color: #fff; background: #3949ab; border-radius: .8mm; padding: 0 1.1mm; }
.ch .tt { font-size: 8.4pt; font-weight: 700; color: #1a237e; }
.ch .acs { margin-left: auto; display: flex; gap: .6mm; }
.im { text-align: center; }
.im img { width: 100%; border: 1px solid #d6dae9; display: block; margin: 0 auto .6mm; }
.cd ul { margin: .2mm 0 0; padding-left: 3.4mm; }
.cd li { font-size: 6.9pt; line-height: 1.34; color: #263238; }
.cd code { font-size: 6.2pt; }
.bd { display: inline-block; min-width: 4.2mm; height: 4.2mm; line-height: 4.2mm; border-radius: 2.1mm; color: #fff; font-weight: 700; font-size: 6.6pt; text-align: center; padding: 0 .8mm; }
.side { display: flex; flex-direction: column; gap: 2mm; min-height: 0; }
.side .box { padding: 1.6mm 2.4mm; }
.side .box h3 { font-size: 9.6pt; }
.side .box li, .side .box p { font-size: 7.4pt; line-height: 1.4; }
.side table.t { font-size: 7pt; }
.side table.t td, .side table.t th { padding: .35mm 1mm; vertical-align: middle; }
.lg2 { list-style: none; padding-left: 0 !important; }
.lg2 li { margin: .4mm 0; }
.lg2 .tag { margin: .3mm .4mm 0 0; }
.dash { display: inline-block; width: 8mm; height: 3.2mm; border: 1.4px dashed #546e7a; vertical-align: middle; border-radius: .4mm; }
.acg { display: grid; grid-template-columns: 1fr 1fr; column-gap: 2mm; row-gap: .5mm; }
.ai { display: flex; align-items: center; gap: 1mm; font-size: 6.9pt; white-space: nowrap; }
.ai .an { flex: 1; overflow: hidden; } .ai .au { color: #3949ab; font-size: 6.5pt; }
table.s td:first-child { text-align: center; width: 6mm; }
table.s td:last-child { white-space: nowrap; }
.warn { border-color: #e6b6b0; background: #fff8f7; }
.warn h3 { color: #b3261e !important; }
.side ol { padding-left: 4mm; }
'''
html = page('自動計算の関連画面 UI 仕様（全体図）', '27 項目が、どの画面のどこに出て、どの欄・ボタンで動くかを 1 枚で。画面はメニューの順（左から）',
            'DV-ACUI', body, '詳細：自動計算項目 関連画面 UI 説明書（DEV-04、A4）／計算の式・丸め：自動計算 項目説明書・実装仕様書（DEV-03 版 1.1）／ロジック：自動計算の全体図（DV-AC）', css)
print(to_pdf('08_自動計算の関連画面UI仕様_開発者', html))
