"""DV-ST FrontEnd の状態管理 詳細仕様（A3 横・1 枚）"""
from common import page, to_pdf, dot_svg
from fx import H, tbl, box, tag, CSS

TREE = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.22; nodesep=0.2;
 node [fontsize=10];
 L [label=<<B>i18n.start</B>（main.tsx・Context ではない）<BR/><FONT POINT-SIZE="8.5">言語 cath.lang。画面の文字を MutationObserver で訳す</FONT>>, fillcolor="#eceff1"];
 A [label=<<B>AppProvider</B>（state/AppContext.tsx・514 行）<BR/><FONT POINT-SIZE="8.5">アプリ全体の状態と操作をまとめた 1 つの Context（useApp）</FONT>>, fillcolor="#e8eaf6", color="#3949ab"];
 O [label=<<B>OptionsProvider</B><BR/><FONT POINT-SIZE="8.5">選択値マスタ（code → カテゴリ）</FONT>>, fillcolor="#e8f5e9", color="#2e7d32"];
 M [label=<<B>Main</B>（App.tsx）<BR/><FONT POINT-SIZE="8.5">ログイン画面／TopBar・SideNav・画面／ダイアログ・トースト・報告書</FONT>>];
 F [label=<<B>FormProvider</B>（app.form）<BR/><FONT POINT-SIZE="8.5">レコードの画面だけ</FONT>>, fillcolor="#fff8e1", color="#c9a400"];
 S [label=<<B>Scope</B>（基点のパス）<BR/><FONT POINT-SIZE="8.5">/report.pci → lesions.0 …</FONT>>, fillcolor="#fff8e1", color="#c9a400"];
 I [label=<<B>入力部品</B> → useField(path)<BR/><FONT POINT-SIZE="8.5">値・変更・必須・ロック・参照</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
 T [label=<<B>画面内の useState</B><BR/><FONT POINT-SIZE="8.5">タブ・ダイアログの開閉・検索語（AppContext 以外に 42 か所）</FONT>>, fillcolor="#f5f5f5"];
 L -> A [style=dashed, label="描画の前に開始"]; A -> O -> M -> F -> S -> I; M -> T [style=dashed];
}}''')

ST = [
    ('settings', '保存先（Local／Remote・URL）', 'localStorage <code>cath.storageSettings</code>', '端末に残る', 'changeSettings'),
    ('tokenRef・user', 'ログインのトークン・利用者', 'ref ＋ sessionStorage <code>cath.auth:&lt;URL&gt;</code>（Local は <code>…:local</code>・8 時間）', 'タブを閉じるまで・期限まで', 'login／logout／401'),
    ('authChecked', '保存済みログインの確認が済んだか', 'state', 'メモリ', '保存先の変更時'),
    ('patients・reports・masters', '一覧用の全件', 'state', 'メモリ（refresh で取り直し）', 'refresh（ログイン後・保存後・削除後）'),
    ('optionCategories', '選択値マスタ（定義と保存済みを合成）', 'state ＋ OptionsProvider', 'メモリ', 'refresh・saveOptionCategory'),
    ('screen', '表示中の画面（12 種）', 'state', 'メモリ（URL に出ない）', 'goto・openReport・newReport'),
    ('original・draft', '開いた時点の写しと編集中の写し <code>{{ patient, report }}</code>', 'state', 'メモリ', 'loadDraft・set・setMany'),
    ('isNew', '新規（未保存）か', 'state', 'メモリ', 'newReport・保存'),
    ('highlight', '変更欄を黄色にするか', 'state', 'メモリ', '確認で「キャンセル」→ true'),
    ('pending', '保留中の画面移動（関数）', 'state', 'メモリ', 'guard → resolvePending'),
    ('confirmState・toastState・printing', '確認ダイアログ・トースト（1 つだけ）・報告書の表示', 'state', 'メモリ', 'confirm・toast・setPrinting'),
    ('filter', '一覧の絞り込み（期間・語・状態）', 'state', 'メモリ', 'setFilter'),
    ('lang', '表示言語', 'localStorage <code>cath.lang</code>', '端末に残る', '言語の切替'),
    ('（Local 版のデータ）', '患者・レポート・マスタ・監査ログ', 'localStorage <code>cath.patients／reports／masters／audit…</code>', '端末に残る', 'LocalStorageAdapter'),
]
st = tbl(['状態', '中身', '置き場所（寿命）', '変える操作'], [[f'<code>{a}</code>', b, f'{c}（{d}）', e] for a, b, c, d, e in ST])
DV = tbl(['派生する値（useMemo）', '計算'], [
    ['<code>isDirty</code>', 'draft があり、isNew または <code>!deepEqual(draft, original)</code>'],
    ['<code>authRequired</code>', 'authChecked かつ user なし → 全画面のログイン画面'],
    ['<code>can(p)</code>', '役割の権限表（auth/permissions.ts）。最終の判断はサーバー'],
    ['<code>filteredReports</code>', 'filter で絞り、施行日・Cine No の新しい順'],
    ['<code>form</code>（FormApi）', 'draft と original があるときだけ作る。readOnly ＝ 確定 または 編集権限なし'],
], 'nw')

SESS = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.36; nodesep=0.3;
 N0 [label=<<B>未選択</B><BR/><FONT POINT-SIZE="8.5">draft ＝ null</FONT>>, fillcolor="#f5f5f5"];
 N1 [label=<<B>読込済</B><BR/><FONT POINT-SIZE="8.5">draft ＝ original</FONT>>, fillcolor="#e3f2fd", color="#1565c0"];
 N2 [label=<<B>新規</B><BR/><FONT POINT-SIZE="8.5">isNew（常に未保存）</FONT>>, fillcolor="#fffde7", color="#c9a400"];
 N3 [label=<<B>編集中</B><BR/><FONT POINT-SIZE="8.5">isDirty：保存ボタンが赤</FONT>>, fillcolor="#ffebee", color="#c62828"];
 G [label=<<B>移動の確認</B><BR/><FONT POINT-SIZE="8.5">pending あり</FONT>>, shape=diamond, fillcolor="#ede7f6", color="#6a1b9a"];
 Y [label=<<B>黄色表示</B><BR/><FONT POINT-SIZE="8.5">highlight ＝ true</FONT>>, fillcolor="#fff59d", color="#c9a400"];
 LG [label=<<B>ログイン画面</B><BR/><FONT POINT-SIZE="8.5">draft は残す</FONT>>, fillcolor="#eceff1"];
 N0 -> N1 [label="openReport"]; N0 -> N2 [label="newReport"]; N1 -> N3 [label="set／setMany"]; N2 -> N3 [label="入力", style=dashed];
 N3 -> N1 [label="save 成功"]; N2 -> N1 [label="save 成功"]; N3 -> G [label="goto・開く・新規\\nログアウト・保存先変更"];
 G -> N1 [label="取消（draft ← original）"]; G -> N0 [label="取消（新規は破棄）", style=dashed]; G -> Y [label="キャンセル"]; Y -> N3 [label="続けて入力"];
 N3 -> LG [label="401", style=dotted]; LG -> N3 [label="ログイン", style=dotted];
}}''')

OPS = [
    ('openReport(id)', 'guard → 取得 → loadDraft（original＝draft・isNew＝false・highlight＝false）', '一覧・集計からは「カテ記録」へ、ほかは今の画面のまま'),
    ('newReport(患者)', 'guard → createReport・主治医などを患者から写す・履歴「新規作成」', '患者あり→カテ記録、なし→患者情報入力'),
    ('goto(画面)', '同じ画面なら何もしない。guard → setScreen', 'draft は変えない。画面内のタブは初期に戻る'),
    ('form.set／setMany', '確定済みは UNLOCKED（status・verified・登録者）以外を無視。status は confirm、verified は verify の権限', 'setMany は値が同じなら書かない'),
    ('save()', '権限 → 必須（患者 ID・氏名・施行日）→ 履歴に「保存（画面名）」→ 患者（変更時）→ レポート → loadDraft（サーバーの返却値）→ refresh', '失敗は draft を残してトースト。401 は「入力内容は残っています」'),
    ('resolvePending(取消)', '新規なら draft・original を消す。既存なら draft ← original。保留の移動を実行', '変更は失われる'),
    ('resolvePending(キャンセル)', 'highlight ＝ true（移動しない）', '保存・読込で false に戻る'),
    ('deleteReport', '権限 → 確認 → 削除。開いていたら draft を消して一覧へ → refresh', ''),
    ('clearSection', '確定済みは不可。確認 → そのセクションを既定値に（保存まで反映しない）', ''),
    ('changeSettings・logout', 'guard → draft・一覧を消して一覧画面へ', 'logout はトークンも消す'),
    ('401（onUnauthorized）', 'セッションとトークンを消し user ＝ null → ログイン画面', 'draft・screen はそのまま。再ログインで続けられる'),
    ('beforeunload', 'isDirty のときブラウザの離脱確認', ''),
]
ops = tbl(['操作', '状態の変化', '補足'], [[f'<code>{a}</code>', b, c] for a, b, c in OPS])

FIELD = tbl(['useField の結果', '決め方'], [
    ['<code>full</code>', 'Scope の基点 ＋ path（「/」で始まれば絶対パス）'],
    ['<code>value／orig</code>', 'draft／original の同じパスの値'],
    ['<code>changed</code>', '<b>highlight かつ</b> 値が original と違う（オブジェクトは JSON で比較）→ 黄色'],
    ['<code>ref</code>', 'ownerOf(full) の主画面に今の画面が無い → 参照欄（薄い青・点線）'],
    ['<code>readOnly</code>', 'form.readOnly（確定・閲覧のみ）または ref'],
    ['<code>refTitle</code>', '「参照のみ：〇〇画面で編集します」／「確定済みのため編集できません」'],
], 'nw')

col1 = box('② 状態の一覧（AppContext ほか）', st) + box('④ 操作ごとの状態の変化', ops)
col2 = box('③ 編集セッションの状態遷移', f'<div class="dg" style="height:96mm">{SESS}</div>'
           '<p class="muted">guard(fn)：isDirty なら fn を pending に置いて確認を出す。そうでなければすぐ実行。対象は画面の移動・別レコードを開く・新規・ログアウト・保存先の変更</p>') + \
    box('⑤ 入力欄の状態（useField）', FIELD) + \
    box('⑧ 注意と課題', '''<ul>
<li>確定・照合は保存しないと残らない。確認で「取消」を選ぶと確定も消える</li>
<li>画面内のタブ・ダイアログは画面ごとの useState。画面を移ると初期に戻り、URL にも出ない</li>
<li>患者 → レポートの順に別々に保存。レポートが失敗すると患者だけ保存済み（draft は未保存のまま）</li>
<li>保存のたびに全件を取り直す（refresh）。件数が増えると重い</li>
<li>状態が 1 つの Context に集まり、どの変更でも全体を再描画。isDirty は入力ごとに全体を deepEqual</li>
<li>トーストは 1 つだけ（新しいもので上書き）</li></ul>''', 'warn')
col3 = box('① 状態の構成（入れ子）', f'<div class="dg" style="height:62mm">{TREE}</div>') + box('派生する値', DV) + \
    box('⑥ レポートの状態（status・verified）', '''<ul>
<li>サイドメニューのボタンは <code>form.set</code> で<b>draft だけ</b>を変える。<b>保存して初めて確定</b></li>
<li>入力中 → 確定：未入力・食い違いが無ければそのまま、あれば確認（「このまま確定する」）</li>
<li>確定中は全欄 readOnly。setMany（自動計算・写し）・クリアも無効。サーバーも内容の変更を 409 で拒否</li></ul>''') + \
    box('⑦ 認証の状態', '''<ul>
<li>保存先が変わると user・トークンを消し、保存済みのセッションを読む（Remote は <code>GET /auth/me</code>）→ authChecked</li>
<li>Local・デモもデモ用の利用者でログイン（ブラウザ内で照合）</li>
<li>ログインで refresh が動き一覧・マスタ・選択値を読み直す（draft は変えない）</li></ul>''')

body = f'<div class="wrap" style="grid-template-columns:160mm 118mm 1fr"><div class="col">{col1}</div><div class="col">{col2}</div><div class="col">{col3}</div></div>'
html = page('FrontEnd の状態管理 詳細仕様', 'アプリ全体の状態・編集中のデータ・未保存と画面移動・入力欄・レポートの状態・認証を、置き場所と遷移と操作で 1 枚に',
            'DV-ST', body, 'ソース：frontend/src（state/AppContext.tsx・screens.ts、form/FormContext.tsx・OptionsContext.tsx、auth/session.ts・permissions.ts、storage/index.ts、App.tsx、components/layout/SideNav.tsx）。詳細は 16-1〜16-4。関連：02 ワークフロー図・06b 共有データの構造図', CSS + '''
.box p, .box li { font-size: 8pt !important; line-height: 1.38 !important; } table.t { font-size: 7.6pt; } table.t td, table.t th { padding: .35mm 1.1mm; line-height: 1.3; } code { font-size: 7.1pt; } .box h3 { font-size: 10.6pt; }
''')
print(to_pdf('16_FrontEnd状態管理_開発者', html))
