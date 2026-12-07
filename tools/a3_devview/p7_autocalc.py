"""DV-AC 自動計算の項目とロジック（A3 横・1 枚）"""
import common
from common import page, to_pdf

common.DATE = '2026-12-03'

K = {  # 種別 → (表示名, 色)
    'view': ('表示のみ', '#1565c0'),
    'save': ('ボタンで算出→保存', '#e65100'),
    'sug': ('提案・判定', '#2e7d32'),
    'abn': ('基準外の色', '#c62828'),
    'chk': ('確認・集計', '#6a1b9a'),
    'mig': ('読込時の移行', '#546e7a'),
}


def tag(k):
    n, c = K[k]
    return f'<span class="tag" style="background:{c}">{n}</span>'


def row(inp, name, fn, logic, out, kinds):
    return (f'<div class="r"><div class="in">{inp}</div><div class="ar">▶</div>'
            f'<div class="lg"><div class="nm">{name}<span class="fn">{fn}</span></div><div class="fx">{logic}</div></div>'
            f'<div class="ar">▶</div><div class="out">{out}</div><div class="kd">{"".join(tag(k) for k in kinds)}</div></div>')


G = [
    ('A', '体格・年齢', [
        row('身長 <b>body.height</b>（cm）<br>体重 <b>body.weight</b>（kg）', 'BSA（体表面積）', 'calc.ts bsa()',
            '0.007184 × 体重<sup>0.425</sup> × 身長<sup>0.725</sup>（DuBois）→ 小数 2 桁', 'カテ記録・カンファ（m²）／LVG の Index・CI／報告書', ['view']),
        row('同上', 'BMI', 'calc.ts bmi()', '体重 ÷ (身長/100)<sup>2</sup> → 小数 1 桁', 'カテ記録・カンファ', ['view']),
        row('生年月日 <b>patient.birthDate</b><br>施行日 <b>header.studyDate</b>', '年齢（満）', 'date.ts ageAt()',
            '年の差 − (誕生日前なら 1)。基準日：施行日（ヘッダ・一覧・報告書）／今日（患者情報・新規作成）', '患者属性ヘッダ・一覧・報告書・患者情報', ['view']),
    ]),
    ('B', '時間', [
        row('開始 <b>exam.startTime</b>・終了 <b>endTime</b>（HH:MM）', '手技時間', 'clinical.ts procedureMinutes()',
            '終了 − 開始（分）。終了 &lt; 開始 なら +24 時間（日付またぎ）', 'カテ記録（分）・報告書', ['view']),
        row('AMI の日時 <b>pci.ami.*</b><br>（発症・入電・病院着・カテ室入室・最初の device）', 'AMI の時間 4 種', 'AmiTab.tsx amiTimes() → date.ts diffMinutes()',
            'D2B ＝ 最初の device − 病院着／O2B ＝ − 発症／入電→病院着／病院着→カテ室。表示「h:mm (n分)」', 'AMI タブ・PCI 基本・J-PCI（分）・集計（D2B 中央値）。<b>D2B &gt; 90 分は赤</b>', ['view', 'abn']),
        row('PCPS の日時 <b>pcps.*</b>', 'PCPS の時間 3 種', 'PcpsScreen.tsx diffMinutes()',
            'PCPS 開始 − 心停止／− 病院着／− カテ室入室', 'PCPS 画面', ['view']),
        row('PCI 施行日 <b>mace.pciDate</b>・各イベントの日付', 'PCI 後経過日数', 'date.ts diffDays()', 'イベント日 − PCI 施行日（日）', 'MACE 画面', ['view']),
    ]),
    ('C', '心機能・血管内', [
        row('LVEDV・LVESV（ml）<br>HR（LVG、無ければカテ記録）・BSA', 'LVG：SV・EF・CO・各 Index', 'calc.ts lvgDerived()',
            'SV＝EDV−ESV／EF＝SV÷EDV×100／CO＝SV×HR÷1000／EDVI・ESVI・SVI＝÷BSA／CI＝CO÷BSA', 'LVG の各欄に<b>書き込む</b>（「SV・EF・Index 算出」ボタン）', ['save']),
        row('血管 CSA・内腔 CSA・最大/最小プラーク厚<br>（pre/post × 部位）', 'IVUS：プラーク CSA・面積率・偏心率', 'calc.ts ivusDerived()',
            'プラーク CSA＝血管−内腔／面積率＝プラーク÷血管×100／偏心率＝(最大−最小)÷最大', 'IVUS の各欄に<b>書き込む</b>（「派生値を算出」ボタン）', ['save']),
    ]),
    ('D', '病変評価', [
        row('CAG の狭窄度（AHA 分類）<br>QCA の %DS（あれば優先）', 'JCS 狭窄度区分（7 区分）', 'clinical.ts jcsBand() / jcsBandFromPct()',
            'AHA→JCS は区間の上限で対応（75→50-69%）。%DS は 0／&lt;25／&lt;50／&lt;70／&lt;90／&lt;100／100', 'CAG 区域表の右端・報告書', ['view']),
        row('術後の残存狭窄（QCA <b>post.pct</b> を優先、無ければ <b>summary.post</b>）・TIMI Post', '病変成功', 'clinical.ts postStenosis() → lesionSuccessSuggest()', '残存 ≤25% かつ TIMI 3 → Success、それ以外 Failure。材料不足は空', 'J-PCI（成否の横）・報告書「（判定）」・確定前の食い違い', ['sug']),
        row('病変長・屈曲・近位蛇行・CTO と閉塞期間・偏心・不整・石灰化・入口部・分岐部・血栓', 'ACC/AHA Type', 'clinical.ts accAhaSuggest()',
            'C 該当 1 つ以上 → C／B 該当 2 つ以上 → B2／1 つ → B1／なし → A。根拠の一覧も返す', 'PCI 病変形態（提案 B2 など）・報告書・確定前の食い違い', ['sug']),
        row('CTO 病変の 5 項目（Blunt・石灰化・屈曲 &gt;45°・長さ ≥20mm・再挑戦）', 'J-CTO スコア', 'clinical.ts jctoScore() / jctoMissing()',
            '「はい」の数（0〜5）。CTO でない・未回答ありは空。最大値をボタンで手技全体へ', 'PCI 病変形態・報告書・確定前の警告（未回答）', ['sug', 'save']),
        row('旧項目 Age of Occlusion', '閉塞期間の推定', 'clinical.ts durationFromAge()', '&lt;1ヶ月・1-3ヶ月 → &lt;3m／&gt;3ヶ月 → ≥3m／不明', '読込時（normalizeReport）に閉塞期間が空なら補う', ['mig']),
    ]),
    ('E', 'リスク', [
        row('J-HBR 主要 15 項目・副次 5 項目（チェック）', 'J-HBR', 'calc.ts judgeHbr()', '主要 ≥1 または 副次 ≥2 → HBR、他は non-HBR。未選択は空', '出血・血栓リスクタブ。<b>HBR は赤</b>', ['sug', 'abn']),
        row('CREDO-Kyoto 8 項目（2 点×4・1 点×4）', 'CREDO-Kyoto 血栓リスク', 'calc.ts credoScore()', '点数の合計。≤1 低／2〜3 中／≥4 高', '同タブ「n 点（区分）」。<b>≥4 は赤</b>', ['sug', 'abn']),
    ]),
    ('F', '基準外の色', [
        row('検査値（入院時・退院時・血ガスなど）', '検査値の基準範囲', 'calc.ts isAbnormal()＋options.ts LAB_*', '下限未満 または 上限超 → ピンク。基準範囲を持つ 66 項目（下限のみ・上限のみもあり）', 'カテ記録の検査値。マウスを乗せると単位と基準', ['abn']),
        row('Pressure Wire の指標', '虚血陽性の目安', 'PressureIvusScreen.tsx ffrFlag / nhprFlag', 'FFR・FFR angio ≤0.80／iFR・RFR・DFR・dPR・Pd/Pa ≤0.89 → ピンク', 'Pressure/IVUS 画面', ['abn']),
    ]),
    ('G', '確認・集計', [
        row('レポート全体（Draft）', '確定前の確認（空欄・食い違い）', 'clinical.ts confirmWarnings() / confirmMismatches()', '空欄：患者・検査 13＋危険因子 9＋合併症／CAG 3／PCI 病変ごと 9＋J-PCI 合併症。食い違い：成否 ≠ 病変成功の判定、Type ≠ ACC/AHA 提案', '確定ボタン（SideNav）の確認ダイアログ。警告のみで確定は止めない', ['chk']),
        row('一覧の絞り込み結果（filteredReports）', '集計（KPI・グラフ）', 'StatsScreen.tsx', '件数・PCI・緊急・確定・照合済・病変数・病変成功率・D2B 中央値、月別・疾病別・検査項目別（上位 12）', '集計画面', ['chk']),
        row('同じ患者の他のレポート', '当院 PCI 歴', 'ConferenceScreen.tsx PrevPciTab', 'Target のある病変を新しい順に：施行日・病変・Device・Pre→Post', 'カンファレンス「Previous PCI」', ['chk']),
    ]),
]

rows = ''.join(f'<div class="g"><div class="gl"><b>{gid}</b><span>{gn}</span></div><div class="gr">{"".join(rs)}</div></div>' for gid, gn, rs in G)
hdr = '<div class="r h"><div class="in">入力（保存されている値）</div><div class="ar"></div><div class="lg">項目名・関数（ファイル）／計算ロジック</div><div class="ar"></div><div class="out">出力・表示先</div><div class="kd">種別</div></div>'

side = f'''
<div class="box"><h3>種別（凡例）</h3><ul class="lg2">
<li>{tag('view')} 描画のたびに計算。<b>保存しない</b>（元の値を直せば常に最新）</li>
<li>{tag('save')} ボタンで計算し<b>入力欄に書き込む</b>。保存され、手で直せる</li>
<li>{tag('sug')} 判定や区分を示すだけ。<b>値を決めるのは医師</b></li>
<li>{tag('abn')} 欄をピンク（赤）にする。値は変えない</li>
<li>{tag('chk')} 確定前の確認や集計に使う</li>
<li>{tag('mig')} 旧データの読込時に 1 度だけ補う</li></ul></div>
<div class="box"><h3>共通の決まり</h3><ul>
<li><b>数値の読み取り</b>：<code>calc.ts num()</code> は Number() で読み、空・数字以外は null。<code>clinical.ts num()</code> はさらに「%」と空白を除いて読む</li>
<li><b>丸め</b>：<code>r(v, d)</code> ＝ Math.round(v×10<sup>d</sup>)÷10<sup>d</sup> の文字列（四捨五入、末尾の 0 は付かない）</li>
<li><b>材料不足</b>：空文字（または null）を返し、画面には何も出さない</li>
<li><b>日時</b>：<code>new Date("日付T時刻")</code>＝端末の時刻帯で計算</li>
<li><b>表示部品</b>：<code>&lt;Calc&gt;</code>（灰色の読み取り専用欄）、<code>abnormal</code> / <code>className="abn"</code> で色</li></ul></div>
<div class="box"><h3>関数の置き場所</h3>
<table class="t"><tr><th>ファイル</th><th>関数</th></tr>
<tr><td>utils/calc.ts（88 行）</td><td>bsa・bmi・lvgDerived・judgeHbr・credoScore・ivusDerived・isAbnormal</td></tr>
<tr><td>utils/clinical.ts（229 行）</td><td>jcsBand・procedureMinutes・jctoScore・durationFromAge・accAhaSuggest・postStenosis・lesionSuccessSuggest・confirmWarnings・confirmMismatches</td></tr>
<tr><td>utils/date.ts（64 行）</td><td>ageAt・diffDays・diffMinutes・fmtMinutes</td></tr>
<tr><td>画面の中</td><td>amiTimes（AmiTab）・ffrFlag/nhprFlag（PressureIvus）・集計（StatsScreen）・当院PCI歴（Conference）</td></tr></table></div>
<div class="box"><h3>テスト（node:test）</h3><ul>
<li><code>test/calc.test.ts</code> 6 件：BSA/BMI・LVG・J-HBR・CREDO・IVUS/基準外・年齢/日数/時間</li>
<li><code>test/clinical.test.ts</code> 8 件：JCS・手技時間・J-CTO・閉塞期間・ACC/AHA・病変成功・移行・確定前の確認</li>
<li>テストが無い：amiTimes・ffrFlag・集計・当院 PCI 歴・confirmMismatches</li></ul></div>
<div class="box warn"><h3>注意点</h3><ul>
<li>LVG・IVUS の算出値は保存されるため、元の値を直しても<b>自動では直らない</b>（再度ボタン）</li>
<li>D2B 中央値は件数が偶数のとき上側の値（平均しない）。AMI 以外も時刻があれば含む</li>
<li>年齢の基準日が画面で違う（施行日／今日）</li>
<li>GFR は入力値で、Cr・年齢・性別からは計算しない。基準範囲は男女共通</li>
<li>Lab→device の時間は計算するが表示していない</li></ul></div>'''

body = f'<div class="wrap"><div class="main">{hdr}{rows}</div><div class="side">{side}</div></div>'
css = '''
.wrap { display: grid; grid-template-columns: 1fr 84mm; gap: 4mm; height: 100%; }
.main { display: flex; flex-direction: column; gap: 1.4mm; min-height: 0; }
.side { display: flex; flex-direction: column; gap: 2.2mm; }
.side .box { padding: 1.8mm 2.6mm; }
.side .box h3 { font-size: 10pt; }
.side .box li, .side .box p { font-size: 7.9pt; line-height: 1.42; }
.side table.t { font-size: 7.4pt; }
.lg2 { list-style: none; padding-left: 0 !important; }
.lg2 li { margin: .5mm 0; }
.warn { border-color: #e6b6b0; background: #fff8f7; }
.warn h3 { color: #b3261e !important; }
.g { flex-shrink: 0; display: grid; grid-template-columns: 13mm 1fr; border: 1.2px solid #c9cfe0; border-radius: 2mm; overflow: hidden; background: #fff; }
.gl { background: #283593; color: #fff; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 1mm; padding: 1mm; }
.gl b { font-size: 13pt; } .gl span { font-size: 8.2pt; writing-mode: vertical-rl; letter-spacing: .1em; font-weight: 700; }
.gr { display: flex; flex-direction: column; }
.r { display: grid; grid-template-columns: 58mm 4mm 1fr 4mm 58mm 27mm; align-items: center; border-top: 1px solid #e3e6f0; padding: .55mm 1.6mm; }
.gr .r:first-child { border-top: 0; }
.r.h { border: 0; padding: 0 1.6mm 0 15mm; font-size: 8pt; font-weight: 700; color: #283593; }
.in, .out { font-size: 7.4pt; line-height: 1.3; color: #37474f; }
.in b, .out b { color: #1a237e; font-weight: 600; }
.ar { color: #9fa8da; font-size: 8pt; text-align: center; }
.lg { padding: 0 1.5mm; }
.nm { font-size: 8.6pt; font-weight: 700; color: #1f2a33; line-height: 1.3; }
.nm .fn { font-family: "DejaVu Sans Mono", monospace; font-size: 6.9pt; font-weight: 400; color: #3949ab; margin-left: 2mm; }
.fx { font-size: 7.5pt; line-height: 1.3; color: #263238; background: #f5f6fb; border-radius: 1mm; padding: .4mm 1.4mm; margin-top: .2mm; }
.kd { display: flex; flex-direction: column; gap: .5mm; align-items: flex-start; padding-left: 1.5mm; }
.kd .tag { font-size: 6.8pt; }
'''
html = page('自動計算の項目とロジック（全体図）', '入力 → 計算 → 表示先を 1 枚で。7 分類・21 項目。どの関数が、どの値から、何を、どこに出すか',
            'DV-AC', body, '凡例の種別は色で区別（表示のみ・保存・提案・基準外・確認・移行）。式の記号：÷ 除算、× 乗算、≤ 以下。詳細は「自動計算 項目説明書・実装仕様書（A4）」', css)
print(to_pdf('07_自動計算の全体図_開発者', html))
