"""DV-FD 機能の概念図 × Domain Model（A3 横・1 枚）"""
from common import page, to_pdf, dot_svg
from fx import H, tbl, box, tag, CSS

G = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.75; nodesep=0.45; splines=true;
 node [fontsize=10.5];
 subgraph cluster_f {{ label=<<B>機能のまとまり</B>>; style="rounded,filled"; fillcolor="#f5f7fb"; color="#9fa8da";
   F1 [label=<<B>受付・記録の開始</B><BR/><FONT POINT-SIZE="9">ログイン／一覧・検索／新規作成／患者情報入力</FONT>>, fillcolor="#e8eaf6"];
   F2 [label=<<B>検査の記録</B><BR/><FONT POINT-SIZE="9">カテ記録／CAG・LVG／PCI／Pressure・IVUS<BR/>画像／PCPS</FONT>>, fillcolor="#e3f2fd"];
   F3 [label=<<B>判定・確認・確定</B><BR/><FONT POINT-SIZE="9">自動計算・判定／保存／確定前の確認<BR/>確定・照合</FONT>>, fillcolor="#fff3e0"];
   F4 [label=<<B>検査の後・経過</B><BR/><FONT POINT-SIZE="9">カンファレンス／MACE／Restudy</FONT>>, fillcolor="#e8f5e9"];
   F5 [label=<<B>出力・活用</B><BR/><FONT POINT-SIZE="9">検査報告書／集計／CSV</FONT>>, fillcolor="#f3e5f5"];
   F6 [label=<<B>管理・記録</B><BR/><FONT POINT-SIZE="9">選択値マスタ／マスタ／監査ログ・変更履歴</FONT>>, fillcolor="#eceff1"];
   {{rank=same; F1; F2; F3; F4; F5; F6}} F1 -> F2 -> F3 -> F4 -> F5 -> F6 [style=invis]; }}
 subgraph cluster_d {{ label=<<B>Domain Model</B>>; style="rounded,filled"; fillcolor="#fffaf3"; color="#ef6c00";
   P [label=<<B>Patient 集約</B><BR/><FONT POINT-SIZE="9">patientId・氏名・アレルギー・既往</FONT>>, fillcolor="#d7e7f7", color="#1565c0"];
   R [label=<<B>CathReport 集約</B>（ルート）<BR/><FONT POINT-SIZE="9">status・verified・version・history・header</FONT>>, fillcolor="#ffe0b2", color="#ef6c00"];
   SA [label=<<B>検査中のセクション</B><BR/><FONT POINT-SIZE="9">cathRecord・cagLvg・pci（lesions・device）<BR/>pressureIvus・images・pcps</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
   SB [label=<<B>検査後のセクション</B><BR/><FONT POINT-SIZE="9">conference・mace・restudy</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
   DS [label=<<B>ドメインサービス</B><BR/><FONT POINT-SIZE="9">clinical.ts・calc.ts（計算・判定・確認）</FONT>>, fillcolor="#fff8e1", color="#c9a400"];
   OM [label=<<B>選択値マスタ・マスタ</B><BR/><FONT POINT-SIZE="9">OptionCategory・Masters</FONT>>, fillcolor="#e8f5e9", color="#2e7d32"];
   AU [label=<<B>利用者・監査</B><BR/><FONT POINT-SIZE="9">AuthUser（役割）・AuditEntry（追記のみ）</FONT>>, fillcolor="#f3e5f5", color="#6a1b9a"];
   {{rank=same; P; R; DS; OM; AU}} P -> R -> DS -> OM -> AU [style=invis]; {{rank=same; SA; SB}} R -> SA [arrowhead=none]; R -> SB [arrowhead=none]; }}
 F1 -> P [label="作成・更新"]; F1 -> R [label="作成（ファクトリ）"]; F1 -> AU [label="認証", style=dotted];
 F2 -> SA [label="更新", penwidth=1.6]; F2 -> DS [label="計算"]; F2 -> OM [label="選択肢・名前", style=dashed];
 F3 -> DS [label="判定・確認", penwidth=1.6]; F3 -> R [label="status・verified・version"]; F3 -> AU [label="記録", style=dotted];
 F4 -> SB [label="更新", penwidth=1.6]; F4 -> SA [label="参照", style=dashed]; F4 -> R [label="他レポートを参照", style=dashed];
 F5 -> R [label="読む（複数）", style=dashed]; F5 -> DS [label="集計・表示", style=dashed];
 F6 -> OM [label="更新"]; F6 -> AU [label="閲覧"];
}}''')

C, U, Rd, K = '<b class="mC">作</b>', '<b class="mU">更</b>', '<span class="mR">参</span>', '<b class="mK">計</b>'
L = '<b class="mL">記</b>'
COLS = ['患者', 'レポート管理<br><small>status・version・history</small>', 'cathRecord', 'cagLvg', 'pci', 'pressure<br>Ivus', 'images・<br>pcps', 'conference・<br>mace・restudy', '判定・計算', '選択値・<br>マスタ', '監査', '利用者']
M = [
    ('ログイン', '', '', '', '', '', '', '', '', '', '', L, Rd),
    ('一覧・検索', Rd, Rd, '', '', '', '', '', '', K + '<small>年齢</small>', '', '', ''),
    ('新規作成', C + Rd, C, C, C, C, C, C, C, '', '', L, ''),
    ('患者情報入力', U, U + '<small>header</small>', '', '', '', '', '', '', '', Rd, L, ''),
    ('カテ記録', Rd + '<small>ヘッダ</small>', U + '<small>header</small>', U, '', '', '', '', '', K + '<small>BSA・年齢 等</small>', Rd, L, ''),
    ('CAG・LVG', '', '', Rd, U, '', '', '', '', K + '<small>JCS・LVG・枝数</small>', Rd, L, ''),
    ('PCI', '', Rd, Rd + '<small>J-PCI</small>', Rd + '<small>SYNTAX 等</small>', U, Rd + '<small>QCA</small>', '', '', K + '<small>Type・成否・HBR</small>', Rd, L, ''),
    ('Pressure・IVUS', '', '', '', '', Rd, U, '', '', K + '<small>色・派生値</small>', Rd, L, ''),
    ('画像・PCPS', '', '', '', '', Rd, '', U, '', K + '<small>PCPS 時間</small>', Rd, L, ''),
    ('カンファレンス', Rd + '<small>感染症・既往</small>', Rd, Rd, Rd, Rd + '<small>他レポート</small>', '', '', U, '', Rd, L, ''),
    ('MACE・Restudy', '', Rd + '<small>施行日</small>', '', '', Rd + '<small>前回 PCI</small>', '', '', U, K + '<small>日数・期間</small>', Rd, L, ''),
    ('保存（全画面）', U, U + '<small>version+1・history</small>', '', '', '', '', '', '', '', '', L + '<small>差分</small>', Rd + '<small>権限</small>'),
    ('確定前の確認', '', Rd, Rd, Rd, Rd, '', '', '', K + '<small>空欄・食い違い</small>', '', '', ''),
    ('確定・照合', '', U + '<small>status・verified</small>', '', '', '', '', '', '', '', '', L, Rd + '<small>confirm・verify</small>'),
    ('検査報告書', Rd, Rd, Rd, Rd, Rd, '', '', '', K + '<small>提案・判定</small>', '', '', ''),
    ('集計', '', Rd + '<small>複数</small>', '', '', Rd, '', '', '', K + '<small>KPI</small>', '', '', ''),
    ('選択値マスタ・マスタ', '', '', '', '', '', '', '', '', '', U, L, Rd + '<small>管理者</small>'),
    ('監査ログ・変更履歴', '', '', '', '', '', '', '', '', '', '', Rd, Rd + '<small>管理者</small>'),
]
mat = '<table class="t mx"><tr><th>機能 ＼ モデル</th>' + ''.join(f'<th>{c}</th>' for c in COLS) + '</tr>' + \
      ''.join('<tr><td class="fn">' + r[0] + '</td>' + ''.join(f'<td>{x}</td>' for x in r[1:]) + '</tr>' for r in M) + '</table>'
leg = f'<p class="muted">{C} 作成　{U} 更新（主に編集する所）　{Rd} 参照　{K} 計算・判定（ドメインサービス）　{L} 監査ログに記録</p>'

OPS = [
    ('新規作成', 'createReport()（ファクトリ）', '既存患者を選ぶか新規患者。レポートは「新規（未保存）」で開く', '保存までは DB に無い'),
    ('入力', 'draft の set／setMany', '主画面以外の共有項目は参照のみ（OWNERSHIP 24 件）', '件数の上限（画面のみ）'),
    ('保存', 'AppContext.save → StorageAdapter', 'サーバーが権限・必須・確定ロック・版・履歴を検査し、差分を監査ログへ', '患者とレポートは別々に保存'),
    ('確定', 'confirmWarnings・confirmMismatches', '確定前の確認（警告のみ）→ status＝確定 → 全欄ロック', 'confirm 権限'),
    ('照合', 'verified の切替', '確定とは独立（未照合 ⇄ 照合済）', 'verify 権限'),
    ('開く', 'normalizeReport（読込時の移行）', '既定値で補い、旧データを今の形に直す（移行作業なし）', '版は開いた時点の値'),
]
ops = tbl(['操作', 'ドメインでの実体', '起きること', '守る決まり'], [list(o) for o in OPS], 'nw')

top = box('① 機能の概念図とドメインモデル（上：機能、下：ドメインモデル。線は「作成・更新・参照・計算」）', f'<div class="dg" style="height:84mm">{G}</div>')
left = box('② 機能 × ドメインモデルの対応表', mat + leg)
right = box('③ 機能から見たドメインの操作', ops) + box('④ 読み取り方', '''<ul>
<li><b>中核はカテレポート集約</b>：「検査の記録」「検査の後・経過」の機能は、CathReport の 1 つのセクションを「更新」し、他のセクションは「参照」する。保存・版・ロックは集約（1 文書）単位</li>
<li><b>判定はドメインサービス</b>：画面側の関数。表示だけのものと、ボタンで書き込んで保存するものがある（資料 07・08）</li>
<li><b>患者は別の集約</b>：patientRef で指す。患者属性は患者情報入力とカテ記録で編集し、他の画面は参照のみ</li>
<li><b>他のレポートを読む機能</b>：当院 PCI 歴・Restudy の取込・過去の CAG コメント・検査値の前回コピー・集計。読むだけで書き換えない</li>
<li><b>管理の機能</b>は集約の外のモデルを扱う。選択値はコードでレポートとつながる</li></ul>''')
body = f'<div class="col" style="height:100%">{top}<div class="wrap" style="grid-template-columns:240mm 1fr;flex:1;min-height:0"><div class="col">{left}</div><div class="col">{right}</div></div></div>'
CSS2 = '''
table.mx { font-size: 7.6pt; } table.mx td, table.mx th { padding: .35mm .7mm !important; } table.mx th { font-size: 7.6pt; text-align: center; line-height: 1.2; } table.mx th small, table.mx td small { display: block; font-size: 6.6pt; color: #5c6e76; font-weight: 400; line-height: 1.15; }
table.mx td { text-align: center; vertical-align: middle; padding: .7mm .8mm; } table.mx td.fn { text-align: left; white-space: nowrap; font-weight: 700; color: #1a237e; }
.mC, .mU, .mK, .mL { display: inline-block; min-width: 4.4mm; border-radius: .8mm; color: #fff; font-size: 7.4pt; padding: 0 .6mm; }
.mC { background: #2e7d32; } .mU { background: #ef6c00; } .mK { background: #c9a400; } .mL { background: #6a1b9a; }
.mR { display: inline-block; min-width: 4.4mm; border: 1px solid #1565c0; color: #1565c0; border-radius: .8mm; font-size: 7.4pt; padding: 0 .6mm; }
'''
html = page('機能の概念図 × Domain Model', '利用者の機能が、どのドメインの要素を作り・更新し・参照し・判定するかを、概念図と対応表で結び付ける',
            'DV-FD', body, 'ソース：frontend/src（screens・state/AppContext・model/defaults・ownership・utils・storage）、backend-node/src（rules.ts・routes）。関連：13 Domain Model・04a システム全体の概念図・07 自動計算の全体図', CSS + CSS2)
print(to_pdf('14_機能の概念図とDomainModel_開発者', html))
