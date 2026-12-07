"""DV-SD 画面 × データモデル（A3 横・1 枚）"""
import pathlib
from common import page, to_pdf, dot_svg
from fx import H, tbl, box, CSS

TN = pathlib.Path(__file__).resolve().parent / 'png_a3ui'

E, Rf, K, CP = '<b class="mE">編</b>', '<span class="mR">参</span>', '<b class="mK">計</b>', '<b class="mP">写</b>'
COLS = ['patient', 'header', 'cathRecord', 'cagLvg', 'pci', 'pressure<br>Ivus', 'images', 'pcps', 'conference', 'mace', 'restudy', '他の<br>レポート', '選択値・<br>マスタ']
ROWS = [
    ('list', '一覧', '/（検索）', [Rf, Rf, '', '', '', '', '', '', '', '', '', Rf + '<small>全件</small>', '']),
    ('patient', '患者情報入力', '/patient', [E, E + '<small>施行日等</small>', '', '', '', '', '', '', '', '', '', Rf + '<small>同じ患者</small>', Rf]),
    ('cath', 'カテ記録', '/report.cathRecord', [E + '<small>ヘッダ</small>', E, E + K, '', '', '', '', '', '', '', '', CP + '<small>前回の検査値等</small>', Rf]),
    ('cag', 'CAG/LVG', '/report.cagLvg', ['', '', Rf + CP + '<small>アプローチ</small>', E + K, '', '', '', '', '', '', '', CP + '<small>過去の所見</small>', Rf]),
    ('restudy', 'Restudy', '/report.restudy', ['', Rf, '', '', '', '', '', '', '', '', E + K, CP + '<small>前回 PCI</small>', Rf]),
    ('pci', 'PCI', '/report.pci', ['', E + '<small>PCI No</small>', Rf + '<small>J-PCI</small>', Rf + '<small>SYNTAX 等</small>', E + K, CP + '<small>QCA</small>', '', '', '', '', '', '', Rf]),
    ('piv', 'Pressure/IVUS', '/report.pressureIvus', ['', '', '', '', '', E + K, '', '', '', '', '', '', Rf]),
    ('images', '画像', '/report.images.n', ['', Rf, '', '', Rf + '<small>病変名</small>', '', E, '', '', '', '', '', '']),
    ('pcps', 'PCPS', '/report.pcps', ['', '', '', '', '', '', '', E + K, '', '', '', '', Rf]),
    ('conf', 'カンファレンス', '/report.conference', [Rf + '<small>感染症・既往</small>', E + '<small>サマリー</small>', Rf, Rf + CP, '', '', '', '', E, '', '', Rf + '<small>当院 PCI 歴</small>', Rf]),
    ('mace', 'MACE', '/report.mace', ['', Rf + '<small>施行日</small>', '', '', '', '', '', '', '', E + K, '', '', Rf]),
    ('stats', '集計', '（絞り込み結果）', ['', Rf, '', '', Rf, '', '', '', '', '', '', Rf + '<small>複数</small>', '']),
    ('print', '検査報告書', '（読み取りのみ）', [Rf, Rf, Rf, Rf, Rf, '', '', '', '', '', '', '', '']),
]
th = '<tr><th colspan="2">画面</th><th>Scope（基点のパス）</th>' + ''.join(f'<th>{c}</th>' for c in COLS) + '</tr>'
trs = ''.join(f'<tr><td class="tn"><img src="{(TN / ("tn_" + f + ".png")).as_uri()}"></td><td class="sn">{n}</td><td class="sp"><code>{p}</code></td>' + ''.join(f'<td>{x}</td>' for x in cells) + '</tr>' for f, n, p, cells in ROWS)
mat = f'<table class="t mx">{th}{trs}</table><p class="muted">{E} 編集（主に入力する所）　{Rf} 参照（表示のみ）　{K} 計算・判定を表示　{CP} ボタンで写す・取り込む（写した後は自分の項目）。header ＝ report.header（施行日・Cine No・PCI No・サマリーなど）</p>'

OWN = [
    ('患者 ID・氏名・フリガナ・性別・生年月日', 'patient.*', '患者情報入力・カテ記録', '全画面のヘッダ'),
    ('感染症・既往歴', 'patient.infection／pastHistory', '患者情報入力', 'カンファレンス'),
    ('施行日・Cine No', 'report.header.*', 'カテ記録・患者情報入力', '全画面のヘッダ'),
    ('PCI No', 'report.header.pciNo', 'カテ記録・患者情報入力・PCI', '全画面のヘッダ'),
    ('透視時間・造影剤・Hb・Cr', 'cathRecord.exam／labs', 'カテ記録', 'PCI（J-PCI）'),
    ('危険因子', 'cathRecord.risk', 'カテ記録', 'PCI（J-PCI）・カンファレンス'),
    ('HBs・HCV・身体所見・Hemodynamics・転帰', 'cathRecord.labs.hbs／hcv・body・hemo・prognosis', 'カテ記録', 'カンファレンス'),
    ('SYNTAX・EuroSCORE・JAPAN・LVG の値', 'cagLvg.cag.*／lvg.values', 'CAG/LVG', 'PCI（基本）・カンファレンス'),
]
own = tbl(['共有項目（OWNERSHIP 24 件をまとめた）', 'パス', '主画面（編集）', '参照する画面'], [[a, f'<code>{b}</code>', c, d] for a, b, c, d in OWN])

COPY = [
    ('前回からコピー', 'カテ記録 › 検査値', '同じ患者の前回レポート', 'cathRecord.labs・risk・body'),
    ('カテ記録のアプローチを反映', 'CAG/LVG › カテーテル', 'cathRecord のアプローチ', 'cagLvg.approach'),
    ('過去の CAG Comment コピー', 'CAG/LVG', '同じ患者の過去レポート', 'cagLvg の所見コメント'),
    ('取得（QCA）', 'PCI › 病変形態', 'pressureIvus.pressure の QCA（病変名が一致）', 'pci.lesions[n].pre／post'),
    ('前回 PCI 病変を取込', 'Restudy', '同じ患者の前回 PCI レポート', 'restudy.lesions・interval'),
    ('CAG コメントをコピー', 'カンファレンス', 'cagLvg のコメント', 'conference の所見'),
    ('施行日を反映', 'MACE', 'header.studyDate', 'mace[n].pciDate'),
]
copy = tbl(['ボタン', '画面', '写す元', '写す先'], [[a, b, c, f'<code>{d}</code>'] for a, b, c, d in COPY])

MECH = dot_svg(f'''digraph G {{ {H} rankdir=LR; ranksep=0.28; nodesep=0.18;
 A [label=<<B>入力部品</B><BR/><FONT POINT-SIZE="9">TextF path="height"</FONT>>, fillcolor="#e3f2fd"];
 S [label=<<B>Scope</B><BR/><FONT POINT-SIZE="9">基点 /report.cathRecord<BR/>＋ body → フルパス</FONT>>];
 U [label=<<B>useField</B><BR/><FONT POINT-SIZE="9">値・必須・変更・ロック<BR/>ownerOf（参照か）</FONT>>, fillcolor="#fff8e1", color="#c9a400"];
 D [label=<<B>draft</B><BR/><FONT POINT-SIZE="9">{{ patient, report }}<BR/>の写し</FONT>>, fillcolor="#fffde7", color="#c9a400"];
 V [label=<<B>保存</B><BR/><FONT POINT-SIZE="9">patients・cath_reports</FONT>>, shape=cylinder, fillcolor="#e8f5e9", color="#2e7d32"];
 A -> S -> U -> D [label="set"]; D -> V [label="保存"]; V -> D [label="開く（normalize）", style=dashed];
}}''')

left = box('① 画面 × データモデルの対応表（12 画面 ＋ 検査報告書）', mat)
right = box('② 画面とデータの結び方', f'<div class="dg" style="height:30mm">{MECH}</div><ul>'
            '<li>入力部品は<b>保存先のパス</b>だけを持つ。画面は <code>&lt;Scope path="/report.pci"&gt;</code> で基点を決め、タブや病変は <code>lesions.n</code> のように足していく</li>'
            '<li>1 つのパスに 1 つの値。<b>同じパスを複数の画面に置けば、同じデータを見る</b>（写しは作らない）</li>'
            '<li>共有項目は <code>ownerOf(path)</code> で主画面を決め、ほかの画面では薄い青・点線の参照欄にして「〇〇で編集 →」のリンクを出す</li>'
            '<li>未保存のまま別の画面へ移ろうとすると確認が出る（「取消」で変更を捨てて移る、「キャンセル」で留まる）。画面ごとに保存して進める</li></ul>') + \
    box('③ 共有項目と主画面（model/ownership.ts）', own) + \
    box('④ 画面をまたぐ写し・取込', copy + '<p class="muted">写した値はその画面の項目になり、元を直しても変わらない（同じパスを見る共有とは違う）</p>')

body = f'<div class="wrap" style="grid-template-columns:214mm 1fr"><div class="col">{left}</div><div class="col">{right}</div></div>'
CSS2 = '''
table.mx { font-size: 7.6pt; } table.mx th { font-size: 7.4pt; text-align: center; line-height: 1.2; padding: .5mm .6mm; }
table.mx td { text-align: center; vertical-align: middle; padding: .5mm .6mm; } table.mx td small { display: block; font-size: 6.4pt; color: #5c6e76; line-height: 1.1; }
table.mx td.tn { padding: .4mm; width: 22mm; } table.mx td.tn img { width: 21mm; display: block; border: 1px solid #c9cfe0; }
table.mx td.sn { text-align: left; font-weight: 700; color: #1a237e; white-space: nowrap; font-size: 8.4pt; } table.mx td.sp { text-align: left; white-space: nowrap; } table.mx td.sp code { font-size: 6.8pt; }
.mE, .mK, .mP { display: inline-block; min-width: 4.2mm; border-radius: .8mm; color: #fff; font-size: 7.2pt; padding: 0 .5mm; margin: 0 .2mm; }
.mE { background: #ef6c00; } .mK { background: #c9a400; } .mP { background: #00838f; }
.mR { display: inline-block; min-width: 4.2mm; border: 1px solid #1565c0; color: #1565c0; border-radius: .8mm; font-size: 7.2pt; padding: 0 .5mm; }
'''
html = page('画面 × データモデル', '各画面が、患者とカテレポートのどの部分を編集し・参照し・計算し・写すのかを、対応表と仕組みで結び付ける',
            'DV-SD', body, 'ソース：frontend/src（screens の Scope・入力部品、form/FormContext.tsx・fields.tsx、model/ownership.ts・defaults.ts）。画面はデモ（1600×900）。関連：06a・06b 共有データ、05b データモデル構成図、09 全体の UI 仕様', CSS + CSS2)
print(to_pdf('15_画面とデータモデル_開発者', html))
