"""DV-ST3 FrontEnd 状態管理 詳細③：フォーム層（FormApi・Scope・useField・ロック・レポートの状態・繰返し）（A3 横）"""
import re
import pathlib
import common
from common import page, to_pdf, dot_svg
from fx import H, tbl, box, CSS

common.DATE = '2026-12-04'
C = lambda s: f'<code>{s}</code>'
SRC = pathlib.Path('/mnt/user-data/uploads/cathreport/frontend/src')

# ① FormApi
FA = tbl(['項目', 'AppContext での値', '使う場所'], [
    [C('value'), 'draft（{ patient, report }）', 'useField・useVal・各画面の計算'],
    [C('original'), 'original（開いた時点・保存直後）', 'useField の changed'],
    [C('set(path, v)'), '権限と確定のチェック → setAt', '入力部品・SideNav のボタン・登録者'],
    [C('setMany(entries)'), '確定・権限なしは無視。値が違うものだけ', '自動計算・前回コピー・繰返し（連動）'],
    [C('highlight'), 'highlight', 'changed の条件'],
    [C('readOnly'), 'status ＝ 確定 ／ edit 権限なし', '全入力・AddRow・DelRow'],
    [C('screen'), 'screen', '参照欄の判定（OWNERSHIP）'],
    [C('goto(s)'), 'goto（guard つき）', '参照欄の「編集する画面へ」リンク'],
], 'nw')

# ② パスの解決
PATH = dot_svg(f'''digraph G {{ {H} rankdir=LR; ranksep=0.3; nodesep=0.12; node [fontsize=9.5]; edge [fontsize=8.5];
 S1 [label=<<B>&lt;Scope path="/report.pressureIvus"&gt;</B><BR/><FONT POINT-SIZE="8">「/」で始まる → 絶対：report.pressureIvus</FONT>>, fillcolor="#fff8e1", color="#c9a400"];
 S2 [label=<<B>&lt;Scope path={{`lesions.${{i}}`}}&gt;</B><BR/><FONT POINT-SIZE="8">親に連結：report.pressureIvus.lesions.0</FONT>>, fillcolor="#fff8e1", color="#c9a400"];
 F1 [label=<useField("<B>mla</B>")<BR/><FONT POINT-SIZE="8">→ report.pressureIvus.lesions.0.mla</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
 F2 [label=<useField("<B>/patient.name</B>")<BR/><FONT POINT-SIZE="8">→ patient.name（Scope を無視）</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
 S1 -> S2; S2 -> F1; S2 -> F2;
}}''')

# ③ set の判定
SET = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.2; nodesep=0.25; node [fontsize=9.5]; edge [fontsize=8.5];
 A [label="form.set(path, v)", fillcolor="#e8eaf6", color="#3949ab"];
 E [label="can('edit')？", shape=diamond, fillcolor="#f5f5f5"];
 P1 [label="path ＝ report.status\\nかつ confirm なし？", shape=diamond, fillcolor="#f5f5f5"];
 P2 [label="path ＝ report.verified\\nかつ verify なし？", shape=diamond, fillcolor="#f5f5f5"];
 L [label="status ＝ 確定 かつ\\nUNLOCKED に無い？", shape=diamond, fillcolor="#f5f5f5"];
 W [label="setAt(draft, path, v)\\n→ 新しい draft", fillcolor="#e8f5e9", color="#2e7d32"];
 X0 [label="何もしない（無音）", fillcolor="#eceff1"];
 X1 [label="トースト「確定・確定解除の権限が…」", fillcolor="#ffebee", color="#c62828"];
 X2 [label="トースト「照合の権限が…」", fillcolor="#ffebee", color="#c62828"];
 X3 [label="何もしない（無音）", fillcolor="#eceff1"];
 A -> E; E -> X0 [label="なし"]; E -> P1 [label="あり"]; P1 -> X1 [label="はい"]; P1 -> P2 [label="いいえ"];
 P2 -> X2 [label="はい"]; P2 -> L [label="いいえ"]; L -> X3 [label="はい"]; L -> W [label="いいえ"];
 {{rank=same; E; X0;}} {{rank=same; P1; X1;}} {{rank=same; P2; X2;}} {{rank=same; L; X3;}}
}}''')

# ④ useField → 表示
UF = tbl(['結果', '決め方', '入力欄の見た目（CSS）'], [
    [C('full'), 'Scope の基点 ＋ path（「/」始まりは絶対）', '<code>data-path</code>（ラジオ）'],
    [C('value'), 'getAt(draft, full)', '―'],
    [C('changed'), '<b>highlight かつ</b> original と違う（オブジェクトは JSON、ほかは null・undefined を "" とみなす）', '<code>.changed</code> 黄色'],
    [C('ref'), 'ownerOf(full) があり、その owner に今の screen が無い', '<code>.ref</code> 薄い青・点線＋「編集する画面へ」'],
    [C('readOnly'), 'form.readOnly または ref', 'disabled'],
    [C('refTitle'), '参照：「参照のみ：〇〇画面で編集します」／確定：「確定済みのため編集できません」', 'title（ツールチップ）'],
    ['（部品側）', 'required で値が空かつ編集可 ／ 基準範囲外（abnormal）', '<code>.req</code> 必須 ／ <code>.abn</code> 異常値'],
], 'nw')

# ⑤ 3 つの「変わったか」
CMP = tbl(['判定', '比べるもの', '方法', '結果の使い道'], [
    [C('isDirty'), 'draft 全体 と original 全体', 'JSON.stringify の一致（新規は常に true）', '保存ボタンの赤・移動確認・離脱確認'],
    [C('changed'), '1 項目の値 と original の値', 'オブジェクトは JSON、それ以外は ?? "" で比較', '黄色表示（highlight のときだけ）'],
    [C('setMany'), '書く値 と 今の draft の値', '<code>!==</code>（オブジェクト・配列は毎回「違う」）', '同じ値の書き込みを省く'],
    [C('save'), 'draft.patient と original.patient', 'deepEqual（JSON）', '患者を保存するか'],
])

# ⑥ OWNERSHIP（ソースから読む）
own_src = (SRC / 'model/ownership.ts').read_text(encoding='utf-8')
SN = {'patient': '患者', 'cathRecord': 'カテ記録', 'cagLvg': 'CAG/LVG', 'pci': 'PCI', 'conference': 'カンファ'}
OWN = []
for m in re.finditer(r"\{ prefix: '([^']+)', owner: \[([^\]]+)\], refs: '([^']+)' \}", own_src):
    owners = [SN.get(x.strip().strip("'"), x) for x in m.group(2).split(',')]
    OWN.append([C(m.group(1).replace('report.', 'r.').replace('patient.', 'p.')), '・'.join(owners), m.group(3)])
assert len(OWN) == 24, len(OWN)
half = (len(OWN) + 1) // 2
own = tbl(['パス（前方一致）', '主画面（編集できる）', 'ほかに表示する画面'], OWN, 'own nw')

# ⑦ レポートの状態
RS = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.35; nodesep=0.5; node [fontsize=10]; edge [fontsize=8.5];
 subgraph cluster_d {{ label=<<B>draft（画面の中だけ）</B>>; fontsize=10; style="rounded,dashed"; color="#c9a400";
  D1 [label=<<B>入力中</B><BR/><FONT POINT-SIZE="8">全項目を編集できる</FONT>>, fillcolor="#e3f2fd", color="#1565c0"];
  D2 [label=<<B>確定</B><BR/><FONT POINT-SIZE="8">readOnly・setMany 無効<BR/>status・verified・登録者だけ変更可</FONT>>, fillcolor="#e8f5e9", color="#2e7d32"];
 }}
 SV [label=<<B>保存済み</B><BR/><FONT POINT-SIZE="8">サーバー／localStorage</FONT>>, fillcolor="#eceff1", shape=cylinder];
 D1 -> D2 [label="「入力中」ボタン（confirm）\\n未入力・食い違いがあれば確認"];
 D2 -> D1 [label="「確定」ボタン（confirm）\\nそのまま入力中へ"];
 D1 -> SV [label="保存", style=dashed]; D2 -> SV [label="保存（ここで確定が残る）", color="#2e7d32", fontcolor="#2e7d32"];
 SV -> D1 [label="取消・開き直し", style=dotted];
}}''')
VF = tbl(['操作', '確定中', '照合（verified）'], [
    ['入力欄・ラジオ・チェック', '読み取り専用（title「確定済みのため編集できません」）', '関係なし（照合しても編集できる）'],
    ['自動計算・前回コピー（setMany）', '無視される', '関係なし'],
    ['繰返しの追加・削除', '押せない（f.readOnly）', '関係なし'],
    ['セクションのクリア（🗑）', 'トースト「確定済みのレポートはクリアできません…」', '関係なし'],
    ['登録者（TopBar）・照合ボタン', '変更できる（UNLOCKED）', 'verify 権限で切替。保存で残る'],
    ['サーバー', '内容の変更を 409 で拒否', '―'],
], 'nw')

col1 = box('① FormApi（app.form）', FA) + box('② パスの解決（Scope → useField）', f'<div class="dg" style="height:30mm">{PATH}</div>') + \
    box('④ useField の結果と入力欄の見た目', UF) + box('⑤ 「変わったか」の判定 4 種', CMP) + \
    box('draft の形（Draft ＝ { patient, report }）', '''<pre class="js">draft
├ patient            … 患者（患者情報入力・カテ記録で編集。保存は別 API）
└ report
   ├ id・patientRef・createdAt・updatedAt
   ├ status（入力中｜確定）・verified（照合）   … UNLOCKED
   ├ header { studyDate・cineNo・pciNo・accessionNo・registrant … }
   ├ cathRecord・cagLvg・pci・pressureIvus・pcps … セクション（🗑 で既定値へ）
   ├ conference・restudy                      … オブジェクト
   ├ mace[]・images[]                          … 配列（クリアで [初期 1 行]／[]）
   └ history[]                                … 保存のたびに 1 行追加</pre>
''')
col2 = box('③ 値を書くとき（form.set）の判定', f'<div class="dg" style="height:92mm">{SET}</div>'
           '<p class="muted">setMany は「draft なし・確定・edit なし」のどれかで全部を無視。UNLOCKED ＝ report.status・report.verified・report.header.registrant。参照欄（ref）は画面で disabled にするだけで、set 自体は拒否しない</p>') + \
    box('⑥ 画面をまたぐ項目の主画面（OWNERSHIP 24 件）', own + '<p class="muted">r. ＝ report.、p. ＝ patient.。ここに無い項目は表示している画面で編集できる</p>')
col3 = box('⑦ レポートの状態（入力中／確定・未照合／照合済）', f'<div class="dg" style="height:66mm">{RS}</div>'
           '<p class="muted">SideNav のボタンは draft だけを変える。保存までは一覧・他の利用者には反映されない。移動確認で「取消」を選ぶと確定・照合も元に戻る</p>' + VF) + \
    box('⑧ 繰返し項目の状態（form/repeat.tsx）', '''<ul>
<li>行の数 ＝ 配列の長さ（最低 1 行を表示：useCount）。最大は LIST_MAX（側副血行 5・グラフト 4・ガイディング 5・マイクロ 4・GW 5・病変 5・Pressure 5・Device 10・MACE 5）</li>
<li><b>追加</b>：末尾に create() を足す。最大数・readOnly で押せない。<code>linked</code> があれば連動する配列も同じ数にそろえて setMany 1 回で書く（例：Pressure Wire の列 ↔ IVUS の Lesion）</li>
<li><b>削除</b>：入力がある行は確認してから。後ろの行を前に詰める。最後の 1 行は消さずに空の行に置き換える</li>
<li>行の番号はキーではなく配列の位置。削除で後ろの行の番号が変わる（タブの選択もずれる）</li>
<li>サーバーは件数を確かめない（画面の最大数だけが制限）</li></ul>''') + \
    box('注意と課題', '''<ul>
<li>edit 権限なしの set は<b>何も言わずに</b>無視（入力欄は readOnly なので通常は起きない）</li>
<li>参照欄の制限は表示だけ。自動計算などの setMany は主画面以外の項目にも書ける</li>
<li>setMany の比較は <code>!==</code> のため、配列・オブジェクトは同じ内容でも毎回書き換わる</li>
<li>changed は highlight のときだけ。確認で「キャンセル」を選ぶまで、どこを変えたかは見えない</li></ul>''', 'warn')

body = f'<div class="wrap" style="grid-template-columns:138mm 132mm 1fr"><div class="col">{col1}</div><div class="col">{col2}</div><div class="col">{col3}</div></div>'
X = '''
.box p, .box li { font-size: 7.9pt !important; line-height: 1.36 !important; } table.t { font-size: 7.2pt; } table.t td, table.t th { padding: .3mm 1mm; line-height: 1.26; }
code { font-size: 6.9pt; } .box h3 { font-size: 10.4pt; } table.own { font-size: 6.6pt; } table.own code { font-size: 6.3pt; }
'''
html = page('FrontEnd 状態管理 詳細③ フォーム層', '入力欄が draft のどこを読み書きするか（パス）・書けるかの判定・黄色と参照の表示・確定のロック・繰返し項目',
            'DV-ST3', body, 'ソース：frontend/src/form/FormContext.tsx・fields.tsx・repeat.tsx、model/ownership.ts・defaults.ts（LIST_MAX）、state/AppContext.tsx（form）、components/layout/SideNav.tsx、utils/path.ts。概要は 16', CSS + X)
print(to_pdf('16-3_FrontEnd状態管理_フォーム層', html))
