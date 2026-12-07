"""DV-RP 繰り返し項目（A3 横・1 枚）"""
from common import page, to_pdf, dot_svg
from fx import H, img, tbl, box, CSS

LIST = [
    ('側副血行', '<code>cagLvg.cag.collaterals</code>', 'CAG/LVG › CAG', '5', '行'),
    ('バイパスグラフト', '<code>cagLvg.cag.grafts</code>', 'CAG/LVG › CAG', '4', '行'),
    ('ガイディングカテーテル', '<code>pci.basic.guiding</code>', 'PCI › 基本', '5', '行'),
    ('マイクロカテーテル', '<code>pci.basic.micro</code>', 'PCI › 基本', '4', '行'),
    ('ガイドワイヤー', '<code>pci.basic.gw</code>', 'PCI › 基本', '5', '行'),
    ('病変（Target）', '<code>pci.lesions</code>', 'PCI の各タブ', '5', '列'),
    ('Device', '<code>pci.lesions[n].device.items</code>', 'PCI › Device・検索用', '10（病変ごと）', '行'),
    ('Pressure Wire ⇔ IVUS Lesion', '<code>pressureIvus.pressure</code> ⇔ <code>.lesions</code>', 'Pressure/IVUS', '5（<b>連動</b>）', '列 ＋ タブ'),
    ('MACE', '<code>mace</code>', 'MACE', '5', 'タブ'),
]
lst = tbl(['項目', '保存先（配列）', '画面', '最大', '形'], [list(r) for r in LIST], 'nw')
FIX = tbl(['固定の数のまま（追加・削除なし）', '数'], [
    ['カンファレンス Previous PCI（他院）<code>conference.prevPci</code>', '5'], ['Treadmill の処方', '6'], ['退院時処方 <code>conference.dischargeRx</code>', '10'],
    ['Restudy の病変 <code>restudy.lesions</code>', '5'], ['カテーテル・CAG のセグメント・検査値など', '名前で固定（配列ではない）'],
])

MODEL = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.3; nodesep=0.12;
 R [label=<<B>CathReport</B><BR/><FONT POINT-SIZE="9">1 検査 ＝ 1 文書</FONT>>, fillcolor="#e8eaf6"];
 C [label="cagLvg.cag"]; B [label="pci.basic"]; L [label=<<B>pci.lesions[ ]</B>  ≤5>, fillcolor="#fff3e0", color="#ef6c00"];
 P [label=<<B>pressureIvus</B>>]; M [label=<<B>mace[ ]</B>  ≤5>, fillcolor="#fff3e0", color="#ef6c00"];
 c1 [label="collaterals[ ] ≤5", fillcolor="#fff3e0", color="#ef6c00"]; c2 [label="grafts[ ] ≤4", fillcolor="#fff3e0", color="#ef6c00"];
 b1 [label="guiding[ ] ≤5", fillcolor="#fff3e0", color="#ef6c00"]; b2 [label="micro[ ] ≤4", fillcolor="#fff3e0", color="#ef6c00"]; b3 [label="gw[ ] ≤5", fillcolor="#fff3e0", color="#ef6c00"];
 d [label=<device.items[ ]  ≤10>, fillcolor="#fff3e0", color="#ef6c00"];
 p1 [label="pressure[ ] ≤5", fillcolor="#fff3e0", color="#ef6c00"]; p2 [label="lesions[ ] ≤5", fillcolor="#fff3e0", color="#ef6c00"];
 R -> C; R -> B; R -> L; R -> P; R -> M; C -> c1; C -> c2; B -> b1; B -> b2; B -> b3; L -> d; P -> p1; P -> p2;
 p1 -> p2 [dir=both, color="#c62828", fontcolor="#c62828", label="同じ番号・同じ数", constraint=false];
}}''')

FLOW = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.3; nodesep=0.35;
 A [label=<<B>＋ 追加</B><BR/><FONT POINT-SIZE="9">AddRowBtn</FONT>>, fillcolor="#e3f2fd"];
 X [label=<<B>✖ 削除</B><BR/><FONT POINT-SIZE="9">DelRowBtn</FONT>>, fillcolor="#ffebee", color="#c62828"];
 F [label=<<B>draft（編集中の写し）</B><BR/><FONT POINT-SIZE="9">set ／ setMany（連動は同時）</FONT>>, fillcolor="#fffde7", color="#c9a400"];
 S [label=<<B>保存</B><BR/><FONT POINT-SIZE="9">レポートを丸ごと PUT</FONT>>];
 V [label=<<B>サーバー</B><BR/><FONT POINT-SIZE="9">権限・確定・版を検査<BR/><B>件数は検査しない</B></FONT>>, fillcolor="#f5f5f5"];
 N [label=<<B>読込時の整形</B><BR/><FONT POINT-SIZE="9">fitList ／ fitPair</FONT>>, fillcolor="#e8f5e9", color="#2e7d32"];
 A -> F; X -> F; F -> S; S -> V; V -> N [label="開くとき"]; N -> F; {{rank=same; A; X}} {{rank=same; S; V; N}}
}}''')

col1 = box('① 対象と最大数（LIST_MAX）', lst + '<p class="muted">最大数は <code>model/defaults.ts</code> の <code>LIST_MAX</code> だけで決まる（画面の部品と読込時の整形が参照）</p>' + FIX) + \
    box('② データの形', f'<div class="dg" style="height:50mm">{MODEL}</div><p class="muted">配列はレポート文書の中にある（別のコレクションではない）。要素は番号で区別し、共通の ID は無い</p>')

col2 = box('③ 追加・削除・保存・読込の流れ', f'<div class="dg" style="height:46mm">{FLOW}</div>') + \
    box('④ 追加と削除の決まり（form/repeat.tsx）', '''<ul>
<li><b>追加</b>：末尾に既定値の要素（<code>create…()</code>）を足す。ボタンに「＋ 名前 n/最大」。最大に達すると押せない（title「最大 n 件まで入力できます」）</li>
<li><b>削除</b>：その要素を除き、<b>後ろを前に詰める</b>。入力があるときだけ確認（「Device2 を削除します。後ろの Device は前に詰めます。」）。空なら確認なし</li>
<li><b>最後の 1 件</b>：削除せず入力をクリア（最低 1 件は残す）</li>
<li><b>連動</b>（<code>linked</code>）：Pressure Wire の列と IVUS の Lesion タブは、追加・削除を同時に行い数をそろえる</li>
<li>確定済み・閲覧のみでは、追加・削除とも押せない</li></ul>''') + \
    box('⑤ 読込時の整形（normalizeReport）', '''<ul>
<li><code>fitList</code>：各要素を既定値で補い、<b>末尾の空の要素を除く</b>（最低 1 件）。途中の空は詰めない（番号を変えない）</li>
<li><code>fitPair</code>：Pressure と IVUS を<b>同じ数</b>にそろえる。末尾の「両方とも空」を除く。病変名は Pressure 側に一本化（旧データは IVUS の部位を移す）</li>
<li>最大数を超えて入っている旧データは消さずに残す（追加だけできない）</li>
<li>以前の固定枠（Device 1〜10、MACE 1〜5）の旧データも移行なしで開ける</li></ul>''')

col3 = box('⑥ 画面', f'''<div class="kv2" style="grid-template-columns:52% 1fr"><div>{img('c_device.png')}</div><p class="muted">PCI › Device：病変ごとに「＋ Device 2/10」、各行の右に ✖（削除）。最終値の行の「算出」は自動計算</p></div>
{img('c_piv.png')}<p class="muted">Pressure/IVUS：「＋ 病変を追加 1/5」（列）と「＋ Lesion 1/5」（タブ）は同じ組の配列で、同時に増減</p>
{img('c_basic.png')}<p class="muted">PCI › 基本：ガイディング・マイクロ・GW の「＋ 追加 n/最大」</p>''') + \
    box('⑦ 役割', tbl(['役割', '追加・削除'], [['管理者・医師・秘書', '○（入力中のレポート）'], ['閲覧', '－'], ['確定済みのレポート', '－（確定を外すまで）']])) + \
    box('⑧ 注意と限界', '''<ul>
<li><b>サーバーは件数を検査しない</b>（上限は画面だけで守る）。API から直接送ると最大を超えて保存できる</li>
<li>削除で番号が詰まるため、番号で結び付いたもの（病変名の一致による QCA 取得・画像の病変・監査ログのパス）がずれる。監査ログには後ろの要素すべてが「変わった」と残る</li>
<li>PCI の病変数（基本 lesionCount・J-PCI・CAG の病変枝数）とは連動しない</li>
<li>最大数を変えるときは <code>LIST_MAX</code> を直す（画面と読込が追従）。サーバーにも検査を足すなら <code>rules.ts</code></li></ul>''', 'warn')

body = f'<div class="wrap" style="grid-template-columns:148mm 122mm 1fr"><div class="col">{col1}</div><div class="col">{col2}</div><div class="col">{col3}</div></div>'
html = page('繰り返し項目（可変の行・列・タブ）', '9 種類の繰り返し項目の最大数・データの形・追加と削除・読込時の整形・画面・注意を 1 枚で',
            'DV-RP', body, 'ソース：frontend/src（model/defaults.ts の LIST_MAX・fitList・fitPair、form/repeat.tsx、screens の AddRowBtn・DelRowBtn）、backend-node/src/rules.ts。画面はデモ', CSS)
print(to_pdf('11_繰り返し項目_開発者', html))
