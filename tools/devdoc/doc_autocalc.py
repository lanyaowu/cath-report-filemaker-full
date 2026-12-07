"""自動計算 項目説明書・実装仕様書（A4 縦）"""
import pathlib, re
import common
from common import build, cover, table
common.DATE = '2026-12-03'

OPT = pathlib.Path('/mnt/user-data/uploads/cathreport/frontend/src/constants/options.ts').read_text(encoding='utf-8')

KIND = {
    'view': ('表示のみ', '#1565c0'), 'save': ('ボタンで算出→保存', '#e65100'), 'sug': ('提案・判定', '#2e7d32'),
    'abn': ('基準外の色', '#c62828'), 'chk': ('確認・集計', '#6a1b9a'), 'mig': ('読込時の移行', '#546e7a'),
}


def tg(k):
    n, c = KIND[k]
    return f'<span class="tag" style="background:{c}">{n}</span>'


common.CSS += '''
.spec { break-inside: auto; margin: 0 0 5mm; }
.spec h3 { margin: 4mm 0 1.5mm; font-size: 11.5pt; color: #1f3b57; border-bottom: 1.5px solid #c9d6e3; padding-bottom: .8mm; }
.spec h3 .id { display: inline-block; font-size: 8.5pt; color: #fff; background: #283593; border-radius: 1mm; padding: 0 1.6mm; margin-right: 2mm; vertical-align: 2px; }
.ex table { width: 100% !important; display: table; }
.akv td.nw { white-space: nowrap; font-weight: 700; color: #1f3b57; background: #f3f6fa; }
.spec pre { margin: 1.5mm 0 0; }
pre { font-family: "DejaVu Sans Mono", "Noto Sans CJK JP", monospace; font-size: 7.8pt; line-height: 1.45; background: #f5f6fb; border: 1px solid #d6dae9; border-radius: 1.5mm; padding: 2mm 3mm; white-space: pre-wrap; break-inside: avoid; }
.ex td { font-family: "DejaVu Sans Mono", "Noto Sans CJK JP", monospace; font-size: 8pt; }
'''


def spec(sid, title, kinds, rows, code=None, ex=None, excap='計算例（テストで確認している値）'):
    h = f'<div class="spec"><h3 id="{sid}"><span class="id">{sid}</span>{title}　{"".join(tg(k) for k in kinds)}</h3>'
    h += '<div class="akv">' + table(['項目', '内容'], rows, ['nw', ''], ['27mm', None]) + '</div>'
    if ex:
        h += '<p style="margin:1.5mm 0 .5mm;font-size:8.6pt;color:#4a5d6a">' + excap + '</p>' + '<div class="ex">' + table(['入力', '結果'], ex, None, ['55%', None]) + '</div>'
    if code:
        h += f'<pre>{code}</pre>'
    return h + '</div>'


B = []
# ---------------------------------------------------------------- 0
B.append('''<h1 class="nobreak" id="s0" style="break-before:page">0　この文書について</h1>
<h2 id="s0-1">目的と範囲</h2>
<p>心カテーテルレポートシステムが<b>入力値から自動で計算・判定・表示する項目</b>について、開発者・アプリ設計者向けに、項目の意味、入力と出力、計算ロジック、実装の場所、テストを説明します。
全体を 1 枚にまとめた「自動計算の項目とロジック（全体図）」（A3・DV-AC）と対で使います。全体図の 21 行を、本書では 24 項目（AC-01〜AC-24）に分けて説明します。</p>
<p><b>版 1.1（2026-12-03）</b>：ソースを見直し、ボタンで算出する 3 項目（AC-25 病変枝数・AC-26 Device の最終値・AC-27 Restudy の取込）を追加しました。この 3 項目は全体図（A3）の初版には載っていません。各項目が画面のどこに出るかは「自動計算項目 関連画面 UI 説明書」（DEV-04）の図 UI-01〜23 にあり、1 章の一覧の「図」の列で引けます。</p>
<h2 id="s0-2">もとにしたもの</h2><ul>
<li>ソース：<code>frontend/src/utils/calc.ts</code>（88 行）・<code>clinical.ts</code>（229 行）・<code>date.ts</code>（64 行）、各画面（AmiTab・PcpsScreen・MaceScreen・LvgTab・PressureIvusScreen・CagTab・LesionTabs・JpciTab・BleedingRiskTab・LabsPanel・StatsScreen・ConferenceScreen・SideNav・ReportPrint）、<code>constants/options.ts</code>。2026-12-03 時点。</li>
<li>テスト：<code>frontend/test/calc.test.ts</code>（6 件）・<code>clinical.test.ts</code>（8 件）。計算例の値はこのテストの期待値です。</li>
<li>BackEnd（backend-node）は自動計算を行いません。計算はすべて画面側（FrontEnd）で行います。</li></ul>
<h2 id="s0-3">種別</h2>''' + table(['種別', '意味', '保存', '項目'], [
    [tg('view'), '画面を描くたびに計算して表示する', '保存しない（元の値を直せば常に最新）', 'AC-01〜08・11・12'],
    [tg('save'), 'ボタンを押したときに計算し、入力欄に書き込む', '保存する（手で直せる。元の値を直しても自動では直らない）', 'AC-09・10・15（手技全体の CTO Score）・25〜27'],
    [tg('sug'), '判定・区分・提案を示す。入力欄の値は変えない', '保存しない（決めた値は医師が入力）', 'AC-13・14・15・17・18'],
    [tg('abn'), '欄をピンク（赤）にする', '保存しない', 'AC-05（D2B）・17・18・19・20'],
    [tg('chk'), '確定前の確認や集計に使う', '保存しない', 'AC-21〜24'],
    [tg('mig'), '旧データを読み込むときに 1 度だけ補う', '次の保存で保存される', 'AC-16'],
], ['nw', '', '', 'nw'], ['30mm', None, '52mm', '34mm']))

# ---------------------------------------------------------------- 1 一覧
LIST = [
    ['AC-01', 'BSA（体表面積）', 'calc.ts bsa', '表示', 'カテ記録・カンファ・LVG・報告書', '○', 'UI-03・06・23'],
    ['AC-02', 'BMI', 'calc.ts bmi', '表示', 'カテ記録・カンファ', '○', 'UI-03'],
    ['AC-03', '年齢', 'date.ts ageAt', '表示', 'ヘッダ・一覧・報告書・患者情報', '○', 'UI-01・02・23'],
    ['AC-04', '手技時間', 'clinical.ts procedureMinutes', '表示', 'カテ記録・報告書', '○', 'UI-02・23'],
    ['AC-05', 'AMI の時間（D2B など 4 種）', 'AmiTab amiTimes', '表示・色', 'AMI・PCI 基本・J-PCI・集計', '－', 'UI-09・13・15・21'],
    ['AC-06', 'STEMI 時間経過シート', 'AmiTab TimelineSheet', '表示', 'AMI（シート）', '－', 'UI-15〜17'],
    ['AC-07', 'PCPS の時間 3 種', 'PcpsScreen', '表示', 'PCPS', '－', 'UI-17'],
    ['AC-08', 'PCI 後経過日数', 'date.ts diffDays', '表示', 'MACE', '○', 'UI-18'],
    ['AC-09', 'LVG：SV・EF・CO・各 Index・CI', 'calc.ts lvgDerived', '保存', 'LVG', '○', 'UI-06'],
    ['AC-10', 'IVUS：プラーク CSA・面積率・偏心率', 'calc.ts ivusDerived', '保存', 'IVUS', '○', 'UI-08'],
    ['AC-11', 'JCS 狭窄度区分', 'clinical.ts jcsBand', '表示', 'CAG 区域表・報告書', '○', 'UI-04・23'],
    ['AC-12', '術後の残存狭窄', 'clinical.ts postStenosis', '表示', '病変成功・報告書', '△', 'UI-10・23'],
    ['AC-13', '病変成功の判定', 'clinical.ts lesionSuccessSuggest', '提案', 'J-PCI・報告書・確定前', '○', 'UI-13・20・23'],
    ['AC-14', 'ACC/AHA Type の提案', 'clinical.ts accAhaSuggest', '提案', 'PCI 病変形態・報告書・確定前', '○', 'UI-10・20・23'],
    ['AC-15', 'J-CTO スコア（＋手技全体）', 'clinical.ts jctoScore', '提案・保存', 'PCI 病変形態・報告書・確定前', '○', 'UI-12'],
    ['AC-16', '閉塞期間の推定', 'clinical.ts durationFromAge', '移行', '読込時', '○', 'UI-12'],
    ['AC-17', 'J-HBR', 'calc.ts judgeHbr', '判定・色', '出血・血栓リスク', '○', 'UI-14'],
    ['AC-18', 'CREDO-Kyoto 血栓リスク', 'calc.ts credoScore', '判定・色', '出血・血栓リスク', '○', 'UI-14'],
    ['AC-19', '検査値の基準範囲', 'calc.ts isAbnormal', '色', 'カテ記録の検査値', '○', 'UI-03'],
    ['AC-20', '圧指標（虚血陽性の目安）', 'PressureIvus ffrFlag/nhprFlag', '色', 'Pressure/IVUS', '－', 'UI-07'],
    ['AC-21', '確定前の確認（空欄）', 'clinical.ts confirmWarnings', '確認', '確定ダイアログ', '○', 'UI-20'],
    ['AC-22', '入力と自動判定の食い違い', 'clinical.ts confirmMismatches', '確認', '確定ダイアログ', '－', 'UI-20'],
    ['AC-23', '集計（KPI・グラフ）', 'StatsScreen', '集計', '集計画面', '－', 'UI-21'],
    ['AC-24', '当院 PCI 歴', 'ConferenceScreen PrevPciTab', '集計', 'カンファレンス', '－', 'UI-22'],
    ['AC-25', '病変枝数（所見から算出）', 'CagTab deriveVessels', '保存', 'CAG', '－', 'UI-05'],
    ['AC-26', 'Device の最終値（最終 Balloon 径など）', 'LesionTabs deriveFinal', '保存', 'PCI Device', '－', 'UI-11'],
    ['AC-27', 'Restudy の期間・前回狭窄度', 'RestudyScreen importPrev', '保存', 'Restudy', '－', 'UI-19'],
]
B.append('''<h1 id="s1">1　自動計算の一覧</h1>
<p>テスト欄：○＝単体テストあり、△＝ほかの関数のテストの中で間接的に確認、－＝テストなし。</p>''' +
         table(['ID', '項目', '関数（ファイル）', '種別', '表示先', 'テスト', '図（DEV-04）'], LIST, ['nw', '', 'nw', 'nw', '', 'c', 'nw'], ['13mm', None, '42mm', '15mm', '36mm', '10mm', '24mm']))

# ---------------------------------------------------------------- 2 共通
B.append('''<h1 id="s2">2　共通の決まり（実装仕様）</h1>
<h2 id="s2-1">数値の読み取り</h2>
<p>数値の欄も文字列（<code>string</code>）で保存されているため、計算の前に数値へ変換します。変換の関数は 2 つあり、規則が少し違います。</p>''' + table(['関数', '規則', '例'], [
    ['<code>calc.ts num()</code>', '空文字・null・undefined → null。<code>Number(s)</code> が有限ならその値、それ以外 → null', '"1.5"→1.5／""→null／"x"→null／"25%"→null'],
    ['<code>clinical.ts num()</code>（非公開）', '前後の空白だけ・空 → null。<b>「%」「％」と空白を取り除いて</b>から Number()', '"25%"→25／" 72 "→72'],
], ['nw', '', ''], ['42mm', None, '56mm']) + '''
<p>全角数字（例：「１７０」）はどちらでも数値にならず、計算結果は空になります。BSA・BMI は <code>!h || !w</code> で判定するため、0 も「未入力」と同じ扱いです。</p>
<h2 id="s2-2">丸め</h2>
<pre>const r = (v: number, d = 1) => { const p = 10 ** d; return String(Math.round(v * p) / p); };</pre>
<p>小数 d 桁で四捨五入した値を<b>文字列</b>で返します。末尾の 0 は付きません（70.0 → "70"、4.90 → "4.9"）。負の値の .5 は 0 の方向へ丸まります（Math.round の性質。現状、負の値になる計算は無い）。</p>
<h2 id="s2-3">材料が足りないとき</h2>
<p>どの計算も、必要な入力が空・数値でない場合は<b>空文字（または null）</b>を返し、画面には何も出しません。エラーは出しません。ボタンで算出する項目のうち AC-09・10・27 は、何も計算できなかったときにトーストで理由を出します。AC-25・26 は材料が無くても 0 や空を書き込みます。</p>
<h2 id="s2-4">日付と時刻</h2><ul>
<li>日付は <code>YYYY-MM-DD</code>、時刻は <code>HH:MM</code> の文字列で保存しています。</li>
<li><code>diffMinutes</code>・<code>diffDays</code> は <code>new Date(...)</code> で日時にしてから差を取ります。<code>"日付T時刻"</code> は<b>端末の時刻帯</b>、日付だけの <code>"YYYY-MM-DD"</code> は UTC として解釈されます（日本時間では結果は同じ）。</li>
<li><code>procedureMinutes</code> は日付を持たず、時刻だけで差を取ります（AC-04）。</li></ul>
<h2 id="s2-5">表示の部品</h2>''' + table(['部品', '使い方'], [
    ['<code>&lt;Calc label value unit /&gt;</code>（form/fields.tsx）', '計算値を表示する読み取り専用の欄（灰色）。<code>className="abn"</code> で赤（D2B・HBR・CREDO）'],
    ['<code>&lt;NumF abnormal={…} /&gt;</code>', '入力欄の背景をピンクにする（検査値・圧指標）。値は変えない'],
    ['<code>app.form.setMany([[path, value], …])</code>', 'ボタンで算出した値を入力欄へ書き込む（AC-09・10）。未保存の変更として扱われる'],
], ['nw', ''], ['70mm', None]) + '''
<h2 id="s2-6">計算のタイミング</h2>
<p>表示のみ・提案・色の項目は React の描画（入力が変わるたび）で計算します。メモ化しているのは集計（<code>useMemo</code>）だけです。計算は軽いため、描画の負担は問題になっていません。
BackEnd は計算値を受け取りも検査もしません（保存される計算値は AC-09・10・15 の手技全体 CTO Score・25〜27 と、AC-16 の移行値だけ）。</p>''')

# ---------------------------------------------------------------- 3 項目別
S = []
S.append('<h1 id="s3">3　項目別の詳細と実装仕様</h1><h2 id="s3-1">3.1　体格・年齢</h2>')
S.append(spec('AC-01', 'BSA（体表面積）', ['view'], [
    ['目的', '体格の指標。LVG の Index・CI の分母にも使う'],
    ['入力', '<code>report.cathRecord.body.height</code>（cm）・<code>body.weight</code>（kg）。カンファレンス画面も同じパスを表示・編集する'],
    ['計算', 'DuBois 式：0.007184 × 体重<sup>0.425</sup> × 身長<sup>0.725</sup>'],
    ['出力', '文字列、m²、小数 2 桁'],
    ['材料不足', '身長・体重のどちらかが空・0・数値でない → 空'],
    ['表示先', 'カテ記録（LabsPanel）・カンファレンス（基本）・LVG（算出のトーストと Index の分母）・検査報告書（「BSA n m²」）'],
    ['保存', 'しない'],
], 'export function bsa(heightCm: string, weightKg: string): string {\n  const h = num(heightCm); const w = num(weightKg);\n  if (!h || !w) return \'\';\n  return r(0.007184 * w ** 0.425 * h ** 0.725, 2);\n}', [['bsa("170","65")', '"1.75"'], ['bsa("","65")', '""']]))
S.append(spec('AC-02', 'BMI', ['view'], [
    ['目的', '体格の指標'], ['入力', 'AC-01 と同じ'], ['計算', '体重 ÷（身長 ÷ 100）<sup>2</sup>'],
    ['出力', '文字列、小数 1 桁（単位表示なし）'], ['材料不足', 'AC-01 と同じ'], ['表示先', 'カテ記録・カンファレンス'], ['保存', 'しない'],
], None, [['bmi("170","65")', '"22.5"'], ['bmi("170","x")', '""']]))
S.append(spec('AC-03', '年齢（満年齢）', ['view'], [
    ['目的', '検査時点の年齢を示す'],
    ['入力', '<code>patient.birthDate</code>、基準日（下記）'],
    ['計算', '年の差を取り、基準日がその年の誕生日より前なら 1 を引く。負なら空'],
    ['基準日', '<b>施行日</b>（<code>report.header.studyDate</code>）：患者属性ヘッダ・一覧・検査報告書／<b>今日</b>：患者情報入力・新規作成ダイアログ'],
    ['出力', '文字列（歳）'], ['材料不足', '生年月日が空・日付でない → 空'], ['保存', 'しない'],
    ['注意', '画面によって基準日が違うため、同じ患者で値が 1 違うことがある（例：過去の検査を開いたとき）'],
], None, [['ageAt("1952-04-12","2026-11-02")', '"74"'], ['ageAt("1952-11-03","2026-11-02")', '"73"（誕生日の前日）']]))

S.append('<h2 id="s3-2">3.2　時間</h2>')
S.append(spec('AC-04', '手技時間', ['view'], [
    ['目的', '手技の所要時間'],
    ['入力', '<code>report.cathRecord.exam.startTime</code>・<code>endTime</code>（HH:MM）'],
    ['計算', '終了 − 開始（分）。<b>終了 &lt; 開始のときは日付をまたいだとみなし 24 時間を足す</b>'],
    ['出力', '数値（分）。画面は「n 分」'], ['材料不足', 'どちらかが HH:MM の形でない → null（空）'],
    ['表示先', 'カテ記録（検査情報）・検査報告書'], ['保存', 'しない'],
    ['注意', '24 時間を超える手技は表せない（日付を持たないため）'],
], 'const p = (t) => { const m = /^(\\d{1,2}):(\\d{2})$/.exec((t ?? \'\').trim()); return m ? +m[1] * 60 + +m[2] : null; };\nreturn b >= a ? b - a : b + 24 * 60 - a;', [['("09:10","10:25")', '75'], ['("23:30","00:40")', '70（日付またぎ）'], ['("9:00","")', 'null']]))
S.append(spec('AC-05', 'AMI の時間（D2B ほか）', ['view', 'abn'], [
    ['目的', 'STEMI の治療までの時間（質の指標）'],
    ['入力', '<code>report.pci.ami.{onset, call, hospArr, cathLab, firstDevice}</code>（各 {date, time}）'],
    ['計算', '<code>amiTimes()</code>：D2B ＝ firstDevice − hospArr／O2B ＝ firstDevice − onset／入電→病院着 ＝ hospArr − call／病院着→カテ室 ＝ cathLab − hospArr／Lab→device ＝ firstDevice − cathLab（計算のみ、表示なし）'],
    ['出力', '分（整数、四捨五入）。AMI タブは <code>fmtMinutes</code> で「h:mm (n分)」、PCI 基本・J-PCI は「n min」'],
    ['色', '<b>D2B &gt; 90 分</b>は赤（AMI タブのみ）'],
    ['材料不足', '日付か時刻のどちらかが空 → null（空）。順序が逆なら負の値をそのまま表示（「-0:15」など）'],
    ['表示先', 'AMI タブ・PCI 基本・J-PCI・集計（D2B 中央値、AC-23）'], ['保存', 'しない'],
], 'export function amiTimes(a) {\n  return { o2b: diffMinutes(a.onset, a.firstDevice), d2b: diffMinutes(a.hospArr, a.firstDevice),\n           door2lab: diffMinutes(a.hospArr, a.cathLab), call2door: diffMinutes(a.call, a.hospArr),\n           lab2device: diffMinutes(a.cathLab, a.firstDevice) };\n}'))
S.append(spec('AC-06', 'STEMI 時間経過シート', ['view'], [
    ['目的', '発症から最初の device までの各区間を一覧する'],
    ['入力', 'AMI の 7 時点（発症・入電/覚知・現場着・現場発・病院着・カテ室入室・最初の device）'],
    ['計算', '入力のある時点を順に並べ、<b>直前の時点との差</b>を <code>fmtMinutes(diffMinutes(前, 今))</code> で表示'],
    ['表示先', 'AMI タブの「時間経過シート」ダイアログ（PCPS と共用の部品）'], ['保存', 'しない'],
]))
S.append(spec('AC-07', 'PCPS の時間 3 種', ['view'], [
    ['入力', '<code>report.pcps.{arrest, hospArr, cathLab, start}</code>（arrest は不明なら 119 番通報時刻）'],
    ['計算', 'PCPS 開始 − 心停止／PCPS 開始 − 病院着／PCPS 開始 − カテ室入室（<code>diffMinutes</code>）'],
    ['出力', '「h:mm (n分)」'], ['表示先', 'PCPS 画面'], ['保存', 'しない'],
]))
S.append(spec('AC-08', 'PCI 後経過日数', ['view'], [
    ['入力', 'MACE 各タブの <code>pciDate</code>（「施行日を反映」ボタンで施行日を入れられる）と、各イベント日・最終受診日・MACE(−) 確認日・MACE(+) 最終確認日'],
    ['計算', '<code>diffDays(pciDate, 日付)</code> ＝ 日付 − PCI 施行日（日、四捨五入）'],
    ['表示先', 'MACE 画面の各日付の横'], ['保存', 'しない'],
], None, [['diffDays("2026-11-01","2026-11-20")', '"19"']]))

S.append('<h2 id="s3-3">3.3　心機能・血管内</h2>')
S.append(spec('AC-09', 'LVG：SV・EF・CO・各 Index・CI', ['save'], [
    ['目的', '左室造影の容積から心機能の指標を求める'],
    ['入力', '<code>report.cagLvg.lvg.values.LVEDV</code>・<code>LVESV</code>（ml）、HR＝<code>lvg.values.HR</code>（空ならカテ記録の <code>cathRecord.hemo.values.HR</code>）、BSA＝AC-01'],
    ['計算', 'SV ＝ EDV − ESV（小数 1）／EF ＝ SV ÷ EDV × 100（%、小数 1）／CO ＝ SV × HR ÷ 1000（L/min、小数 2）／LVEDVI・LVESVI・LVSVI ＝ 各値 ÷ BSA（小数 1）／CI ＝ CO ÷ BSA（小数 2）'],
    ['条件', 'EDV・ESV が数値で EDV &gt; 0 のとき。CO は HR があるとき、Index は BSA があるとき、CI は両方あるとき'],
    ['起動', 'LVG タブの「SV・EF・Index 算出」ボタン。結果を <code>report.cagLvg.lvg.values.{LVSV, EF, CO, LVEDVI, LVESVI, LVSVI, CI}</code> へ書き込み、「算出しました（BSA n）」を表示'],
    ['材料不足', '何も計算できない → トースト「LVEDV・LVESV を入力してください」'],
    ['保存', '<b>する</b>（通常の入力値として保存。手で直せる）'],
    ['注意', 'EDV・ESV・身長・体重・HR を後で直しても、算出値は<b>自動では直らない</b>。ESV &gt; EDV でも負の SV をそのまま書き込む'],
], None, [['lvgDerived("120","50","1.6","70")', 'LVSV 70・EF 58.3・CO 4.9・LVEDVI 75・LVESVI 31.3・LVSVI 43.8・CI 3.06'], ['lvgDerived("","50","1.6","70")', '{}（何も書かない）']]))
S.append(spec('AC-10', 'IVUS：プラーク CSA・プラーク面積率・偏心率', ['save'], [
    ['入力', '<code>report.pressureIvus.lesions[i].{pre, post}.{vesselCSA, lumenCSA, maxPT, minPT}.{lesion, proximal, distal}</code>'],
    ['計算', 'プラーク CSA ＝ 血管 CSA − 内腔 CSA（小数 2）／プラーク面積率 ＝（血管 − 内腔）÷ 血管 × 100（%、小数 1）／偏心率 ＝（最大 − 最小プラーク厚）÷ 最大（小数 2）'],
    ['条件', '面積系は血管・内腔が数値で血管 &gt; 0。偏心率は最大・最小が数値で最大 &gt; 0'],
    ['起動', 'IVUS タブの「派生値を算出（プラークCSA・面積率・偏心率）」ボタン。pre/post × 3 部位をまとめて計算し、<code>{phase}.plaqueCSA.{pos}</code>・<code>plaqueBurden</code>・<code>eccentricity</code> に書き込む'],
    ['材料不足', '1 つも計算できない → トースト「血管CSA・内腔CSA（偏心率は最大/最小プラーク厚）を入力してください」'],
    ['保存', '<b>する</b>'], ['注意', 'AC-09 と同じく、元の値を直しても自動では直らない'],
], None, [['ivusDerived("10","4","1.0","0.2")', 'plaqueCSA 6・plaqueBurden 60・eccentricity 0.8']]))

S.append('<h2 id="s3-4">3.4　病変評価</h2>')
S.append(spec('AC-11', 'JCS 狭窄度区分（7 区分）', ['view'], [
    ['目的', 'AHA 分類（目視）や QCA の実測値を、JCS 標準（SEAMAT）の 7 区分に揃える'],
    ['区分', '0%／1-24%／25-49%／50-69%／70-89%／90-99%／100%'],
    ['AHA → JCS', 'Normal・0 → 0%／Irregular・25 → 1-24%／50 → 25-49%／75 → 50-69%／90 → 70-89%／99 → 90-99%／100 → 100%（施設の決定により<b>区間の上限</b>で対応付け。AHA 75%＝51〜75% → 50-69%）'],
    ['実測 → JCS', '<code>jcsBandFromPct</code>：0 → 0%／&lt;25／&lt;50／&lt;70／&lt;90／&lt;100／100。0 未満・100 超・数値でない → 空'],
    ['優先', '<code>jcsBand(aha, qca)</code> は QCA の値があればそれを優先'],
    ['表示先', 'CAG の区域表の右端（AHA のみ）・検査報告書（CAG の区域、PCI の術前→術後の %DS）'], ['保存', 'しない'],
], None, [['jcsBand("75")', '"50-69%"'], ['jcsBand("75","72")', '"70-89%"（QCA 優先）'], ['jcsBandFromPct("24.9")', '"1-24%"'], ['jcsBandFromPct("120")', '""']]))
S.append(spec('AC-12', '術後の残存狭窄', ['view'], [
    ['入力', 'PCI 病変の <code>post.pct</code>（QCA の %DS）、無ければ <code>summary.post</code>（基本タブの Post）'],
    ['計算', '<code>num(l.post?.pct) ?? num(l.summary?.post)</code>（「%」を除いて読む）'],
    ['使い先', 'AC-13 病変成功・検査報告書の「術前→術後」'], ['保存', 'しない'],
]))
S.append(spec('AC-13', '病変成功の判定', ['sug'], [
    ['規則', 'J-PCI の定義：<b>術後の残存狭窄 ≤ 25% かつ TIMI Post ＝ 3 → Success</b>、それ以外 → Failure'],
    ['入力', 'AC-12、<code>summary.timiPost</code>'],
    ['材料不足', '残存狭窄か TIMI Post が空 → 空（判定しない）'],
    ['表示先', 'J-PCI タブの成否の横（入力と違えば強調）・検査報告書（成否が空なら「（判定 Success）」）・確定前の食い違い（AC-22）'],
    ['保存', 'しない。成否（<code>l.success</code>）は医師が入力'],
], None, [['post 0・TIMI 3', 'Success'], ['post 25・TIMI 3', 'Success'], ['post 30・TIMI 3', 'Failure'], ['post 0・TIMI 2', 'Failure'], ['summary.post 0・post.pct 40・TIMI 3', 'Failure（QCA 優先）']]))
S.append(spec('AC-14', 'ACC/AHA Type の提案', ['sug'], [
    ['入力', '病変長（<code>lengthA</code> の数値、無ければ <code>lengthB</code> の区分）、<code>angulation</code>、<code>proximalTortuosity</code>、<code>morph.*</code>（CTO・偏心・不整・石灰化・入口部・分岐部・血栓）、CTO の閉塞期間（<code>cto.duration</code>、無ければ旧 Age of Occlusion を AC-16 で推定）'],
    ['C の特徴', '病変長 &gt;20mm／近位部の高度蛇行（Severe）／屈曲 &gt;90°／完全閉塞 ≥3 か月／完全閉塞で期間「不明」（3 か月以上として扱う）'],
    ['B の特徴', '病変長 10〜20mm／近位部の中等度蛇行（Moderate）／屈曲 45〜90°／完全閉塞 &lt;3 か月／完全閉塞で期間未入力（3 か月未満として仮判定）／偏心性／輪郭不整／石灰化／入口部／分岐部／血栓'],
    ['判定', 'C の特徴が 1 つ以上 → <b>C</b>／B が 2 つ以上 → <b>B2</b>／B が 1 つ → <b>B1</b>／なし → <b>A</b>'],
    ['材料不足', '病変形態・屈曲・蛇行・病変長のどれも未入力 → null（提案なし）'],
    ['出力', '<code>{ type, c: 根拠[], b: 根拠[] }</code>。画面は「提案 B2」と根拠を表示'],
    ['表示先', 'PCI 病変形態タブ・検査報告書（Type が空なら「（提案 B2）」）・確定前の食い違い（AC-22）'],
    ['保存', 'しない。Type は医師が入力'],
    ['注意', 'ACC/AHA 分類の全基準ではなく、本アプリで入力できる特徴だけで判定する（例：変性した静脈グラフト、側枝保護の可否は含まない）'],
], 'const type = c.length ? \'C\' : b.length >= 2 ? \'B2\' : b.length === 1 ? \'B1\' : \'A\';',
    [['lengthA 8', 'A'], ['lengthA 15', 'B1'], ['lengthA 15＋石灰化', 'B2'], ['lengthB ">20mm"', 'C'], ['CTO・期間 unknown', 'C'], ['血栓＋入口部＋屈曲 45-90°', 'B2（根拠 3 つ）']]))
S.append(spec('AC-15', 'J-CTO スコア', ['sug', 'save'], [
    ['対象', '病変形態で CTO ＝ yes の病変'],
    ['項目', 'Blunt stump／閉塞部の石灰化／屈曲 &gt;45°／閉塞長 ≥20mm／再挑戦（過去に不成功）の 5 項目（yes/no）'],
    ['計算', 'yes の数（0〜5）。<b>5 項目すべてに回答があるときだけ</b>計算'],
    ['材料不足', 'CTO でない・未回答がある → null。未回答の数は <code>jctoMissing()</code> で数え、確定前の確認（AC-21）に出す'],
    ['手技全体', '「病変の最大値を反映」ボタンで、各病変の最大値を <code>report.pci.ctoScore</code> に書き込む（保存される）'],
    ['表示先', 'PCI 病変形態タブ・検査報告書'],
], None, [['CTO でない病変', 'null'], ['4 項目回答・1 項目未回答', 'null'], ['yes 3・no 2', '3']]))
S.append(spec('AC-16', '閉塞期間の推定（旧データの移行）', ['mig'], [
    ['目的', '旧項目「Age of Occlusion」から新項目「閉塞期間」（&lt;3m／≥3m／unknown）を補う'],
    ['規則', '「&lt;1ヶ月」「1-3ヶ月」・「&lt;」で始まる → &lt;3m／「&gt;3ヶ月」・「&gt;」で始まる・「以上」を含む → ≥3m／「不明」→ unknown／それ以外 → 空'],
    ['起動', '<code>normalizeReport()</code>（model/defaults.ts）で、CTO かつ閉塞期間が空の病変に適用。AC-14 でも閉塞期間が空のときに使う'],
    ['保存', '読込後の次の保存で保存される'],
], None, [['"<1ヶ月"・"1-3ヶ月"', '"<3m"'], ['">3ヶ月"', '">=3m"'], ['"不明"', '"unknown"']]))

S.append('<h2 id="s3-5">3.5　出血・血栓リスク</h2>')
S.append(spec('AC-17', 'J-HBR（日本版高出血リスク）', ['sug', 'abn'], [
    ['入力', '<code>report.pci.risk.hbrMajor</code>（主要 15 項目）・<code>hbrMinor</code>（副次 5 項目）のチェック'],
    ['規則', '<b>主要 1 つ以上 または 副次 2 つ以上 → HBR</b>、それ以外 → non-HBR。何もチェックが無い → 空'],
    ['表示', '「High Bleeding Risk: HBR」。HBR は赤'], ['保存', 'しない'],
    ['項目の定義', 'constants/options.ts の HBR_MAJOR・HBR_MINOR（例：主要＝低体重・フレイル、eGFR&lt;30、Hb&lt;11、抗凝固薬の長期服用 など／副次＝75 歳以上、eGFR 30〜59、Hb 11.0〜12.9 など）'],
], None, [['チェックなし', '""'], ['主要 1', 'HBR'], ['副次 1', 'non-HBR'], ['副次 2', 'HBR']]))
CREDO = [r for r in re.findall(r"\['(\w+)', '([^']+)', (\d)\]", OPT[OPT.index('CREDO_ITEMS'):OPT.index('CREDO_POINTS')])]
S.append(spec('AC-18', 'CREDO-Kyoto 血栓リスクスコア', ['sug', 'abn'], [
    ['入力', '<code>report.pci.risk.credo</code> の 8 項目のチェック'],
    ['点数', '／'.join(f'{l} {p} 点' for _, l, p in CREDO)],
    ['計算', 'チェックした項目の点数の合計。<b>≤1 → 低リスク／2〜3 → 中リスク／≥4 → 高リスク</b>'],
    ['表示', '「n 点（区分）」。チェックが 1 つも無ければ空。<b>4 点以上は赤</b>'], ['保存', 'しない'],
], None, [['1 点', '1・低リスク'], ['1＋2 点', '3・中リスク'], ['1＋2＋2 点', '5・高リスク']]))

S.append('<h2 id="s3-6">3.6　基準外の色</h2>')
S.append(spec('AC-19', '検査値の基準範囲', ['abn'], [
    ['入力', 'カテ記録の検査値（<code>report.cathRecord.labs.*</code>）'],
    ['規則', '<code>isAbnormal(value, lo, hi)</code>：値が数値で、下限があり値 &lt; 下限、または上限があり値 &gt; 上限 → 基準外（ピンク）'],
    ['基準範囲', 'constants/options.ts の LAB_*（<code>[キー, 表示名, 単位, 下限?, 上限?]</code>）。91 項目のうち 66 項目が範囲を持つ（下限のみ：GFR ≥60・HDL ≥40・SaO2 ≥95）。一覧は付録 A'],
    ['表示', '入力欄をピンクにする。マウスを乗せると「単位 基準 下限〜上限」'], ['保存', 'しない'],
    ['注意', '基準範囲は<b>男女共通</b>（例：Hb 11.6〜16.8、Cr 0.46〜1.07）。GFR は入力値で、Cr・年齢・性別からの eGFR の計算は無い'],
], None, [['isAbnormal("42", 10, 40)', 'true'], ['isAbnormal("", 10, 40)', 'false'], ['isAbnormal("25", 10, 40)', 'false']]))
S.append(spec('AC-20', '圧指標（虚血陽性の目安）', ['abn'], [
    ['入力', 'Pressure Wire 各列の <code>metrics.*</code>'],
    ['規則', 'FFR・FFR angio ≤ 0.80 → ピンク（<code>ffrFlag</code>）／iFR・RFR・DFR・dPR・Baseline Pd/Pa ≤ 0.89 → ピンク（<code>nhprFlag</code>）。充血時の iFR などは対象外'],
    ['表示', '入力欄をピンクにし、表の下に目安を注記'], ['保存', 'しない'],
    ['実装', 'PressureIvusScreen.tsx の中の関数（utils に無いためテストも無い）'],
]))

S.append('<h2 id="s3-7">3.7　確定前の確認・集計</h2>')
S.append(spec('AC-21', '確定前の確認（必須の空欄）', ['chk'], [
    ['起動', 'サイドメニューの「確定」ボタン（SideNav）。結果をダイアログに一覧し、<b>警告のみで確定は止めない</b>'],
    ['患者・検査', '施行日・性別・生年月日・身長体重・待機/緊急・検査の目的・術者・アプローチ・手技の開始/終了時刻・造影剤量・透視時間・総線量'],
    ['危険因子・既往', 'DM・HT・HL・喫煙・心筋梗塞の既往・心不全の既往・PCI 歴・CABG 歴・腎不全（空のものをまとめて 1 行）、合併症の有無（カテ記録）'],
    ['CAG（目的に CAG がある、または検査項目に「CAG」）', 'Dominance・セグメントの狭窄度（1 つも無い）・病変枝数'],
    ['PCI（目的に PCI、検査項目に「PCI」、または Target のある病変）', 'Target が 1 つも無い／病変ごと：Type・de novo/再狭窄・術前狭窄度・術後狭窄度・TIMI Pre・TIMI Post・成否・閉塞期間（CTO）・J-CTO（未回答）／J-PCI の手技に関連する合併症'],
    ['根拠', '「心臓カテーテル検査・治療レポート 標準項目解説書」の必須（◎）のうち、本アプリにある項目（ソースのコメントより）'],
]))
S.append(spec('AC-22', '入力と自動判定の食い違い', ['chk'], [
    ['規則', 'Target のある病変ごとに、<b>成否が AC-13 の判定と違う</b>、または <b>Type が AC-14 の提案と違う</b>ときに 1 行出す'],
    ['表示', '確定ダイアログ（AC-21 と同じ）。例：「PCI 病変 #5 LMT：Type「B1」が自動提案「B2」と異なる」'],
    ['注意', '判定・提案が空（材料不足）のときは比べない'],
]))
S.append(spec('AC-23', '集計（KPI・グラフ）', ['chk'], [
    ['対象', '一覧の絞り込み結果（<code>app.filteredReports</code>）'],
    ['KPI', '検査件数／PCI 件数（目的 PCI、または Target のある病変がある）／緊急（urgency＝緊急）／確定／照合済／PCI 病変数（Target あり）／病変成功率（成否 Success または Device 結果 Success ÷ 病変数、整数 %）／D2B 中央値'],
    ['D2B 中央値', 'AC-05 の D2B が計算できたレポートの値を並べ、<code>sorted[floor(n/2)]</code>。<b>件数が偶数のときは上側の値</b>（2 つの平均ではない）。AMI 以外でも時刻が入っていれば含む'],
    ['グラフ', '月別（施行日の年月順）・疾病別（件数の多い順）・検査項目別（検査項目を「,」「、」空白で分けて数え、上位 12）'],
    ['実装', 'StatsScreen.tsx の <code>useMemo</code>'],
]))
S.append(spec('AC-24', '当院 PCI 歴', ['chk'], [
    ['規則', '同じ患者（patientRef）の<b>ほかの</b>レポートのうち、Target のある病変を持つものを施行日の新しい順に並べ、病変ごとに 1 行：施行日・病変（targetSub＋target）・Device（名称 サイズx長さ）・Pre% → Post%'],
    ['表示先', 'カンファレンス「Previous PCI」タブの「当院PCI歴（自動）」。他院 PCI 歴は手入力の別表'],
    ['注意', '読み込み済みの一覧（app.reports）から作るため、一覧の取得件数の上限（既定 5,000 件）を超えた古いレポートは出ない'],
]))
S.append('<h2 id="s3-8">3.8　ボタンで算出する補助（版 1.1 で追加）</h2>')
S.append(spec('AC-25', '病変枝数（所見から算出）', ['save'], [
    ['目的', 'CAG の区域表の狭窄度から、病変枝数と LMT・LAD・LCX・RCA のチェックを入れる'],
    ['起動', 'CAG タブ右の「所見から算出」ボタン（title「75%以上（LMTは50%以上）の狭窄から算出」）'],
    ['入力', '<code>report.cagLvg.cag.segments.*.stenosis</code>'],
    ['規則', '有意狭窄：75・90・99・100。LMT（LMT5）だけ 50 以上。<br>LAD＝LAD6〜10、LCX＝LCX11・HL・LCX12〜15、RCA＝RCA1〜4PD のどれかが有意。<br>枝数＝［LAD または LMT］＋［LCX または LMT］＋［RCA］の数（<b>LMT 病変は 2 枝と数える</b>）'],
    ['出力', '<code>cag.lesions</code> を <code>{ count: "n", LMT, LAD, LCX, RCA }</code> で丸ごと書き換える（チェックは true／false）'],
    ['材料不足', '狭窄度が無ければ 0 枝・チェックなしを書き込む（トーストなし）'],
    ['保存', 'する（手で直せる。区域表を直しても自動では直らない）'],
], """const LMT = sig(['LMT5'], true);
const LAD = sig(['LAD6', 'LAD7', 'LAD8', 'LAD9', 'LAD10']);
const LCX = sig(['LCX11', 'HL', 'LCX12', 'LCX13', 'LCX14', 'LCX15']);
const RCA = sig(['RCA1', 'RCA2', 'RCA3', 'RCA4AV', 'RCA4PD']);
const count = [LAD || LMT, LCX || LMT, RCA].filter(Boolean).length;""", [['#6 100%・#13 90%', '2 枝（LAD・LCX）'], ['LMT5 50% のみ', '2 枝（LMT にチェック、LAD・LCX はチェックなし）']], '計算例（テストなし。1 行目はデモ画面で確認、2 行目はソースから）'))
S.append(spec('AC-26', 'Device の最終値（最終 Balloon 径・総 Stent 長・MaxPress）', ['save'], [
    ['起動', 'PCI「Device」タブの「最終Balloon径／総Stent長, MaxPress」行の「算出」ボタン（病変ごと）'],
    ['入力', '<code>report.pci.lesions.n.device.items[]</code> の category・size・length・pressure'],
    ['規則', '最終 Balloon 径：category が Balloon・NC・Scoring・Cutting・DCB を含む Device の size の<b>最大</b>／総 Stent 長：category が DES・BMS を含む Device の length の<b>合計</b>／MaxPress：全 Device の pressure の最大。0 以下・数値でない値は除く'],
    ['出力', '<code>device.final.{balloon, stentLen, maxPress}</code>。<code>String(数値)</code> で丸めない'],
    ['材料不足', '該当が無い欄は空にする（既に入っていた値も消える）'],
    ['保存', 'する'],
    ['注意', 'category の判定は部分一致（正規表現）。ステント長の合計は小数を足すと <code>0.1+0.2</code> 型の誤差が出うる（現実の長さは整数のため実害は小さい）'],
], None, [['DES 4.0×18 @14・NC Balloon 4.5×8 @16', '4.5／18／16']], '計算例（テストなし。デモ画面で確認）'))
S.append(spec('AC-27', 'Restudy の期間・前回狭窄度（前回PCI病変を取込）', ['save'], [
    ['起動', 'Restudy 画面右上の「前回PCI病変を取込（前回の施行日）」ボタン'],
    ['前回 PCI', '同じ患者の、施行日がこのレポートより<b>前</b>で、Target のある病変を持つレポートのうち最新のもの'],
    ['規則', '病変（Target あり、かつ「Restudy に出さない」が off）を最大 5 件：病変名＝targetSub＋target、前回Post(%)＝<code>post.pct</code>、空なら <code>summary.post</code>（AC-12 と同じ考え方。ただし「%」は除かない）。<br>期間（月）＝ round（施行日の差の日数 ÷ 30.4）'],
    ['出力', '<code>restudy.lesions</code>（5 行。今回％・Late loss などは空にする）・<code>restudy.interval</code>'],
    ['材料不足', '前回 PCI が無い → トースト「前回のPCIレコードがありません」'],
    ['保存', 'する（取込の後に手で入れた今回％などは、再取込で消える）'],
], None, [['前回 11/02、今回 11/17（15 日）', '期間 0 ヶ月'], ['前回 4/1、今回 10/1（183 日）', '期間 6 ヶ月']], '計算例（テストなし。1 行目はデモ画面で確認、2 行目はソースから）'))
B.append(''.join(S))

# ---------------------------------------------------------------- 4 テスト
B.append('''<h1 id="s4">4　テスト</h1>
<h2 id="s4-1">現在のテスト</h2>''' + table(['ファイル', 'テスト名', '対象'], [
    ['calc.test.ts', 'BSA（DuBois）・BMI', 'AC-01・02'],
    ['calc.test.ts', 'LVG：SV・EF・各 Index', 'AC-09'],
    ['calc.test.ts', 'J-HBR：主要1つ以上 または 副次2つ以上', 'AC-17'],
    ['calc.test.ts', 'CREDO-Kyoto：点数とリスク区分', 'AC-18'],
    ['calc.test.ts', 'IVUS 派生値・基準値外', 'AC-10・19'],
    ['calc.test.ts', '日付：年齢・日数差・時間差', 'AC-03・08（diffMinutes は差の絶対値だけ確認）'],
    ['clinical.test.ts', '狭窄度：AHA 分類 → JCS 区分', 'AC-11'],
    ['clinical.test.ts', '手技時間：日付をまたぐ場合を含む', 'AC-04'],
    ['clinical.test.ts', 'J-CTO：CTO 以外・未回答は null、5 項目回答で合計', 'AC-15'],
    ['clinical.test.ts', '閉塞期間：旧 Age of Occlusion から推定', 'AC-16'],
    ['clinical.test.ts', 'ACC/AHA：特徴から A/B1/B2/C を提案', 'AC-14'],
    ['clinical.test.ts', '病変成功：術後 ≤25% かつ TIMI 3', 'AC-12・13'],
    ['clinical.test.ts', '旧データの移行', 'AC-16（normalizeReport 経由）'],
    ['clinical.test.ts', '確定時の警告', 'AC-21'],
], ['nw', '', ''], ['30mm', None, '58mm']) + '''
<h2 id="s4-2">追加するとよいテスト</h2>''' + table(['対象', '確かめること'], [
    ['AC-05 amiTimes', 'D2B・O2B などの組み合わせ、日付をまたぐ場合、片方が空のとき null'],
    ['AC-20 圧指標', 'FFR 0.80 は陽性・0.81 は陰性、iFR 0.89／0.90 の境界。utils へ移してからテストする'],
    ['AC-22 confirmMismatches', '成否・Type の食い違いが出る／判定が空なら出ない'],
    ['AC-23 集計', '偶数件の D2B 中央値、病変成功率の分母と分子、PCI 件数の数え方'],
    ['AC-24 当院 PCI 歴', '同じ患者・自分以外・Target ありだけが並ぶこと、新しい順'],
    ['数値の読み取り', '全角数字・「%」付き・空白付きの入力（2 つの num() の違いを固定する）'],
    ['AC-25〜27', '画面の中の関数を utils へ移し、LMT の数え方、category の判定、期間の丸め（15 日→0、16 日→1）を確かめる'],
], ['nw', ''], ['46mm', None]))

# ---------------------------------------------------------------- 5 課題
B.append('''<h1 id="s5">5　課題と改善の提案</h1>''' + table(['#', '現状', '提案', '優先'], [
    ['1', 'LVG・IVUS の算出値は保存されるため、元の値を直しても古い値が残る（AC-09・10）', '算出値は表示のみにして保存しない、または元の値が変わったら「再算出してください」と知らせる', '高'],
    ['2', '数値の読み取りが 2 種類（calc.ts は「%」を受け付けない）。全角数字はどちらも読めない', '1 つの共通関数にまとめ、全角→半角・「%」・空白の扱いを統一してテストする', '中'],
    ['3', '年齢の基準日が画面で違う（施行日／今日）', '患者情報入力では「今日の年齢」と明記するか、施行日の年齢も並べる', '低'],
    ['4', 'D2B 中央値が偶数件で上側の値。STEMI 以外の時刻も含む', '中央値は 2 つの平均にし、対象を STEMI（疾病・緊急）に絞る条件を決める', '中'],
    ['5', '圧指標の判定が画面の中にあり、テストが無い（AC-20）', 'utils/clinical.ts へ移し、境界値のテストを追加する', '中'],
    ['6', 'GFR は手入力。基準範囲は男女共通（AC-19）', 'Cr・年齢・性別から eGFR（日本人の推算式）を計算して表示する。Hb・Cr などの基準範囲を性別で分ける', '中'],
    ['7', 'Lab→device の時間は計算するが表示していない（AC-05）', '表示するか、計算をやめる', '低'],
    ['8', '造影剤量・線量の目安の計算が無い', '造影剤量／eGFR の比、総線量の目安との比較を自動計算に加える（UI 改善提案書 A-03）', '中'],
    ['9', 'clinical.ts の先頭コメントに「Thymeleaf 版（Java）と両方を直す」とある（旧構成の記載）', 'コメントを現在の構成に合わせる', '低'],
    ['10', 'BackEnd は計算値を検査しない', '報告書・J-PCI 提出など外へ出す値は、サーバー側でも同じ関数で再計算できるよう共通パッケージにする（改善提案書 DV-33）', '低'],
    ['11', 'AC-25〜27 は画面の中に書かれ、テストが無い。全体図（A3）の初版にも載っていない', 'utils/clinical.ts へ移してテストを付ける。全体図に「ボタンで算出する補助」の群を加える', '中'],
    ['12', 'AC-26 は該当の Device が無いと既存の値を空で上書きする。AC-27 は再取込で手入力の今回％などを消す', '上書きする前に確認ダイアログを出す', '低'],
], ['c', '', '', 'c'], ['8mm', None, None, '12mm']))

# ---------------------------------------------------------------- 付録
labs = []
names = {'LAB_CHEM_1': '生化学 1', 'LAB_CHEM_2': '生化学 2', 'LAB_CBC': '血算', 'LAB_ENDO': '内分泌', 'LAB_DISCHARGE': '退院時', 'LAB_GAS': '血ガス', 'LAB_LEGACY': '旧項目'}
for nm, jp in names.items():
    m = re.search(r'export const ' + nm + r': LabDef\[\] = \[(.*?)\n\];', OPT, re.S)
    for r in re.findall(r"\[([^\[\]]*)\]", m.group(1)):
        p = [x.strip().strip("'") for x in r.split(',')]
        if len(p) > 3:
            labs.append([jp, p[1], p[2] or '－', p[3] if len(p) > 3 else '', p[4] if len(p) > 4 else ''])
half = (len(labs) + 1) // 2
def lt(rows):
    return table(['区分', '項目', '単位', '下限', '上限'], rows, ['nw', '', 'nw', 'n', 'n'], ['17mm', None, '17mm', '13mm', '13mm'])
B.append(f'''<h1 id="sA">付録 A　検査値の基準範囲（{len(labs)} 項目）</h1>
<p>constants/options.ts の定義（基準範囲を持つ項目のみ）。空欄はその側の基準なし。「生化学 3」は基準範囲を持つ項目が無いため省略。</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:4mm">{lt(labs[:half])}{lt(labs[half:])}</div>''')

body = '\n'.join(B)
cov = cover('自動計算<br>項目説明書・実装仕様書', '開発者・アプリ設計者の視点', 'DEV-03', [
    ('対象', '心カテーテルレポートシステム（frontend）の自動計算・判定・基準外表示 27 項目（版 1.1）'),
    ('読者', '開発・保守の担当者、アプリ設計者'),
    ('関連資料', '自動計算項目 関連画面 UI 説明書（DEV-04）、自動計算の項目とロジック（全体図・A3、DV-AC）、ソースコード説明書（DEV-01）、テストケース説明書（DEV-02）'),
    ('もとにしたもの', '2026-12-03 時点のソースとテスト'),
])
print(build('自動計算_項目説明書_実装仕様書_A4縦', '自動計算 項目説明書・実装仕様書', cov, body))
