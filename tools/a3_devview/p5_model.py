from common import page, to_pdf, dot_svg, F

H = f'''graph [fontname="{F}", fontsize=11, bgcolor="transparent", nodesep=0.3, ranksep=0.55, newrank=true, compound=true];
 node [fontname="{F}", fontsize=9.5, shape=box, style="rounded,filled", fillcolor="#ffffff", color="#7986cb", margin="0.12,0.05"];
 edge [fontname="{F}", fontsize=8.5, color="#5d6b86", fontcolor="#283593", arrowsize=0.65];'''

# ================= 5a 概念図 =================
CON = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.5;
 subgraph cluster_p {{ label=<<B>患者集約</B><BR/><FONT POINT-SIZE="8.5">ルート：Patient（id）</FONT>>; style="rounded,filled"; fillcolor="#eef5fc"; color="#5b8cc0";
   P [label=<<B>Patient</B>（ルート）<BR/><FONT POINT-SIZE="8">patientId は一意（索引）</FONT>>, fillcolor="#d7e7f7"];
   ADM [label="Admission[ ]\\n病歴総括（値）"]; P -> ADM [arrowhead=diamond, dir=back, arrowtail=diamond]; }}
 subgraph cluster_r {{ label=<<B>カテレポート集約</B><BR/><FONT POINT-SIZE="8.5">ルート：CathReport（id）＝ 整合性・同時更新・監査の単位</FONT>>; style="rounded,filled"; fillcolor="#fff7ee"; color="#c9772e";
   R [label=<<B>CathReport</B>（ルート）<BR/><FONT POINT-SIZE="8">status・verified・history・version</FONT>>, fillcolor="#fde3c8", color="#c9772e"];
   S [label=<<B>9 セクション</B><BR/><FONT POINT-SIZE="8">cathRecord・cagLvg・pci・pressureIvus<BR/>pcps・conference・mace・images・restudy</FONT>>, fillcolor="#ffffff", color="#d9935a"];
   L [label=<<B>病変 PciLesion</B><BR/><FONT POINT-SIZE="8">配列の番号 i で区別（ID なし）</FONT>>, fillcolor="#ffebee", color="#c62828"];
   D [label=<<B>DeviceItem</B><BR/><FONT POINT-SIZE="8">番号 j</FONT>>];
   PC [label=<<B>PressureCol / IvusLesion</B><BR/><FONT POINT-SIZE="8">番号 N で対</FONT>>];
   IM [label=<<B>ImageItem</B><BR/><FONT POINT-SIZE="8">id あり</FONT>>];
   VO [label=<<B>値オブジェクト</B><BR/><FONT POINT-SIZE="8">Triple・NameSize・DateTime<BR/>YN・PM・UMU・Flags・StrMap</FONT>>, shape=note, fillcolor="#f5f5f5", color="#9e9e9e"];
   R -> S [dir=back, arrowtail=diamond]; S -> L [dir=back, arrowtail=diamond, label="0..5"]; L -> D [dir=back, arrowtail=diamond, label="0..10"];
   S -> PC [dir=back, arrowtail=diamond, label="0..5"]; S -> IM [dir=back, arrowtail=diamond]; S -> VO [style=dotted, arrowhead=none]; }}
 subgraph cluster_m {{ label=<<B>参照データ</B>>; style="rounded,filled"; fillcolor="#f1f8f2"; color="#4c9a5a";
   M [label=<<B>Masters</B><BR/><FONT POINT-SIZE="8">医師・病院・Device（名前）</FONT>>, fillcolor="#e8f5e9", color="#4c9a5a"];
   O [label=<<B>OptionCategory</B><BR/><FONT POINT-SIZE="8">items：code・label・labels・active</FONT>>, fillcolor="#e8f5e9", color="#4c9a5a"]; }}
 subgraph cluster_a {{ label=<<B>認証・監査</B>>; style="rounded,filled"; fillcolor="#f7f2fb"; color="#8a63b0";
   U [label=<<B>AuthUser</B><BR/><FONT POINT-SIZE="8">users.json</FONT>>, fillcolor="#f3e5f5", color="#8a63b0"];
   A [label=<<B>AuditEntry</B><BR/><FONT POINT-SIZE="8">追記のみ・changes[ ]</FONT>>, fillcolor="#f3e5f5", color="#8a63b0"]; }}
 R -> P [label="patientRef（ID 参照）", penwidth=1.8, color="#283593"];
 S -> O [label="値はコード（参照ではない）", style=dashed, color="#4c9a5a", fontcolor="#2e7d32", constraint=false];
 S -> M [label="名前を写す", style=dashed, color="#4c9a5a", fontcolor="#2e7d32", constraint=false];
 A -> R [label="targetId", style=dotted, color="#8a63b0", fontcolor="#6b4590", constraint=false]; A -> P [label="targetId", style=dotted, color="#8a63b0", fontcolor="#6b4590", constraint=false]; U -> A [label="username", style=dotted, color="#8a63b0", fontcolor="#6b4590", dir=back];
 L -> PC [label="名前の一致", style=dashed, color="#c62828", fontcolor="#c62828", constraint=false];
 D -> M [style=invis]; VO -> U [style=invis]; IM -> O [style=invis];
}}''')

INV = [
    ('レポートは存在する患者を指す', 'サーバー', 'upsertReport（400）'),
    ('患者 ID（patientId）は重複しない', 'DB', '一意の索引（sparse）'),
    ('レポートがある患者は削除できない', 'サーバー', 'DELETE /patients（409）'),
    ('保存は保存済みの version と一致したときだけ', 'サーバー', 'checkVersion・replaceOne 条件（409）'),
    ('確定中は内容を変えない（状態・照合・登録者を除く）', 'サーバー＋画面', 'checkReportSave（409）／readOnly・UNLOCKED'),
    ('状態・照合の変更はそれぞれ confirm・verify 権限', 'サーバー＋画面', 'checkReportSave（403）／can()'),
    ('登録履歴は追加のみ、記録者はログイン利用者', 'サーバー', 'checkReportSave（409）・stampHistory'),
    ('繰り返し項目は LIST_MAX まで', '画面のみ', 'AddRowBtn（サーバーは検査しない）'),
    ('pressure[N] と IVUS lesions[N] は同じ数', '画面', 'Linked 配列・fitPair'),
    ('選択値の既存コードは削除しない（使用停止のみ）', 'サーバー＋画面', 'checkOptionItems（400）／validateCategory'),
    ('必須：患者 ID・氏名・施行日', '画面', 'save()（サーバーは patientRef・header を必須）'),
    ('確定前の推奨項目・自動判定との一致', '警告のみ', 'confirmWarnings・confirmMismatches'),
]
inv_rows = ''.join(f'<tr><td>{a}</td><td class="c">{b}</td><td>{c}</td></tr>' for a, b, c in INV)

CSS_A = '''
.g { height: 100%; display: grid; grid-template-columns: 1fr 118mm; gap: 4mm; }
.right { display: flex; flex-direction: column; gap: 2.6mm; }
'''
body_a = f'''<div class="g">
<div class="panel"><h2>A．集約・エンティティ・値オブジェクトと参照のしかた</h2><div class="fig">{CON}</div>
  <div style="font-size:8.6pt;color:#4a5d66;line-height:1.5">◆ は含む（同じ文書に入る）。集約をまたぐ参照は <b>ID（patientRef）だけ</b>。病変・Device・Pressure の列は<b>配列の番号</b>で区別し、画面をまたぐ病変の対応は<b>名前の一致</b>（キーなし）。選択値は<b>コード</b>、マスタは<b>名前</b>を写して持つ（参照の整合性は取らない）。</div></div>
<div class="right">
  <div class="box"><h3>B．不変条件と、守っている場所</h3>
    <table class="t"><tr><th>条件</th><th>場所</th><th>実装</th></tr>{inv_rows}</table></div>
  <div class="box"><h3>C．境界の決め方</h3><ul>
    <li><b>整合性の単位＝1 文書</b>：保存・確定・version・監査はレポート 1 件ごと。患者は別の単位（別の version）</li>
    <li><b>トランザクションなし</b>：患者とレポートの保存は 2 回。片方だけ成功することがある</li>
    <li><b>削除</b>：レポートは物理削除（deleteReport 権限）。監査ログには DELETE_REPORT が残る</li>
    <li><b>時間の扱い</b>：日付は文字列（YYYY-MM-DD）、時刻は HH:MM、作成・更新は ISO 文字列</li></ul></div>
  <div class="box"><h3>D．設計上の課題（モデル）</h3><ul>
    <li>病変に安定した ID が無い → 改名・並べ替えで他画面との対応が切れる</li>
    <li>病変数の欄が 3 つ（pci.basic・jpci.bg・cag.lesions）で連動しない</li>
    <li>マスタの名前を写すため、医師名などの変更は過去のレポートに及ばない（意図どおりだが検索は名前の一致）</li></ul></div>
</div></div>'''
html_a = page('データモデルの概念図', '集約の境界、エンティティと値オブジェクト、参照のしかた、不変条件と守っている場所', 'DV-DMC', body_a,
              '用語は DDD（集約・エンティティ・値オブジェクト）による整理。実装上のクラスは無く、TypeScript の型と関数で表現している。', CSS_A)
print(to_pdf('05a_データモデル概念図_開発者', html_a))

# ================= 5b 構成図 =================
LEAF = [('header', 9, '施行日・Cine No・PCI No・受付番号・秘書確認・提出・QCA・登録者・summary'),
        ('cathRecord', 232, 'exam・doctors（術者・助手は固定 3）・hemo・prognosis・other・body・labs・risk・complications'),
        ('cagLvg', 227, 'approach・catheters・cag（segments・collaterals[≤5]・grafts[≤4]・lesions）・lvg'),
        ('pci', 310, 'basic（guiding[≤5]・micro[≤4]・gw[≤5]）・lesions[≤5]（device.items[≤10]）・jpci・risk・ami'),
        ('pressureIvus', 90, 'pressure[≤5]・lesions[同数]'),
        ('pcps', 26, '時刻・operators（固定 3）・detail'),
        ('conference', 63, 'prevPci（固定 5）・scinti・mdct・ucg・treadmill（prescriptions 固定 6）・dischargeRx（固定 10）'),
        ('mace', 29, 'MaceEntry[≤5]：死亡・ACS・脳卒中・心不全・出血・再血行再建・その他'),
        ('images', '可変', 'ImageItem[ ]（件数の上限なし・1 枚 1.5MB まで）'),
        ('restudy', 10, 'date・interval・lesions（固定 5）'),
        ]
rows = []
for k, n, d in LEAF:
    rows.append(f'<TR><TD ALIGN="LEFT" BGCOLOR="#fff7ee"><B>{k}</B></TD><TD ALIGN="RIGHT" BGCOLOR="#fff7ee">{n}</TD><TD ALIGN="LEFT"><FONT POINT-SIZE="10">{d}</FONT></TD></TR>')
TREE = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.35;
 P [shape=plain, label=<<TABLE BORDER="1.3" COLOR="#5b8cc0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4" STYLE="rounded">
   <TR><TD COLSPAN="3" BGCOLOR="#5b8cc0"><FONT COLOR="white"><B>Patient</B>　41 項目</FONT></TD></TR>
   <TR><TD ALIGN="LEFT">識別</TD><TD ALIGN="LEFT" COLSPAN="2"><FONT POINT-SIZE="8.5">id・patientId・name・kana・sex・birthDate</FONT></TD></TR>
   <TR><TD ALIGN="LEFT">連絡・保険</TD><TD ALIGN="LEFT" COLSPAN="2"><FONT POINT-SIZE="8.5">zip・address・phone・mobile・emergency・insurance</FONT></TD></TR>
   <TR><TD ALIGN="LEFT">安全</TD><TD ALIGN="LEFT" COLSPAN="2"><FONT POINT-SIZE="8.5">allergy（7）・infection（5）・dnar</FONT></TD></TR>
   <TR><TD ALIGN="LEFT">担当・病歴</TD><TD ALIGN="LEFT" COLSPAN="2"><FONT POINT-SIZE="8.5">primaryDoctor・ward・referral・pastHistory ほか・admissions[ ]</FONT></TD></TR></TABLE>>];
 R [shape=plain, label=<<TABLE BORDER="1.3" COLOR="#c9772e" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4" STYLE="rounded">
   <TR><TD COLSPAN="3" BGCOLOR="#c9772e"><FONT COLOR="white"><B>CathReport</B>　管理情報＋9 セクション</FONT></TD></TR>
   <TR><TD ALIGN="LEFT"><B>管理</B></TD><TD></TD><TD ALIGN="LEFT"><FONT POINT-SIZE="8.5">id・patientRef・status・verified・history[ ]・createdAt・updatedAt（＋サーバーの version）</FONT></TD></TR>
   <TR><TD><B>セクション</B></TD><TD><B>項目</B></TD><TD ALIGN="LEFT"><B>構成</B>（[≤n]＝可変・LIST_MAX、固定 n＝固定長）</TD></TR>
   {''.join(rows)}</TABLE>>];
 P -> R [label="1 対 多\\npatientRef", penwidth=1.8, color="#283593"];
}}''')

MAP = [('TypeScript の型', 'types/model.ts', 'Patient・CathReport・Masters・Draft'),
       ('既定値', 'model/defaults.ts', 'create*（全項目が空・繰り返しは 1 件）・SECTION_FACTORIES'),
       ('画面の値', 'Draft', '{patient, report}。パスで参照'),
       ('API の JSON', 'routes/api.ts', 'id・version（withVersion）。一覧は images.dataUrl なし'),
       ('MongoDB', 'db.ts', 'patients・cath_reports（_id＝id）。masters は _id="default"'),
       ('Local Storage', 'LocalStorageAdapter', 'cath.patients・cath.reports（配列で 1 キー）'),
       ('監査ログ', 'auditDiff', '平坦化したパス（例 pci.lesions.0.target）')]
map_rows = ''.join(f'<tr><td><b>{a}</b></td><td class="mono" style="background:none">{b}</td><td>{c}</td></tr>' for a, b, c in MAP)

CSS_B = '''
.g { height: 100%; display: grid; grid-template-columns: 1fr 112mm; gap: 4mm; }
.right { display: flex; flex-direction: column; gap: 2.6mm; }
'''
body_b = f'''<div class="g">
<div class="panel"><h2>A．型の構成と項目数（既定値から自動で数えた末端の項目数。繰り返しは 1 件分）</h2><div class="fig">{TREE}</div>
  <div style="font-size:8.6pt;color:#4a5d66">項目数は <code>createEmptyReport()</code>・<code>createEmptyPatient()</code> の末端の値を数えた数（2026-12-02）。PCI は病変 1・Device 1 件、Pressure/IVUS は 1 組、MACE は 1 件の場合。固定長の配列（術者 3 など）は 1 件分で数える。</div></div>
<div class="right">
  <div class="box"><h3>B．同じデータの表現（層ごと）</h3><table class="t"><tr><th>層</th><th>場所</th><th>形</th></tr>{map_rows}</table></div>
  <div class="box"><h3>C．繰り返しの種類</h3><table class="t">
    <tr><th>種類</th><th>例</th><th>扱い</th></tr>
    <tr><td>可変（LIST_MAX）</td><td>病変 5・Device 10・Pressure 5・MACE 5・側副血行 5・グラフト 4・GC 5・マイクロ 4・GW 5</td><td>追加・削除ボタン。読込時に末尾の空を除く（fitList）</td></tr>
    <tr><td>固定長</td><td>術者・助手 3、PCPS 術者 3、当院 PCI 歴 5、負荷処方 6、退院処方 10、Restudy 病変 5</td><td>常に同じ数の欄を表示</td></tr>
    <tr><td>上限なし</td><td>images・history・admissions</td><td>画像は追加順、履歴は追記のみ</td></tr></table></div>
  <div class="box"><h3>D．型の決まり</h3><ul>
    <li>入力値は<b>文字列</b>で持つ（数値も）。計算時に <code>num()</code> で変換</li>
    <li>3 値以上の選択は文字列の列挙（YN・PM・UMU・Timing）、空は <code>''</code></li>
    <li>チェックの集まりは <code>Flags</code>（Record&lt;string, boolean&gt;）、検査値は <code>StrMap</code></li>
    <li>任意のキーを持つ表（segments・catheters・pressures）は Record で、キーは constants/options.ts の定義</li></ul></div>
</div></div>'''
html_b = page('データモデルの構成図', '型の階層と各セクションの項目数、層ごとの表現、繰り返しの種類と型の決まり', 'DV-DMS', body_b,
              '項目数は既定値から自動で数えた値で、入力項目一覧（Excel）の項目数とは数え方が異なる。', CSS_B)
print(to_pdf('05b_データモデル構成図_開発者', html_b))
