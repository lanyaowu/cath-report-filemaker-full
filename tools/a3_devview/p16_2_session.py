"""DV-ST2 FrontEnd 状態管理 詳細②：編集セッションと保存の流れ（A3 横）"""
import common
from common import page, to_pdf, dot_svg, mmd_svg
from fx import H, tbl, box, CSS, flow, LANES_CSS

common.DATE = '2026-12-04'
C = lambda s: f'<code>{s}</code>'

FSM = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.32; nodesep=0.25;
 node [fontsize=10.5]; edge [fontsize=8.8];
 N0 [label=<<B>未選択</B><BR/><FONT POINT-SIZE="8.5">draft・original ＝ null<BR/>form ＝ null</FONT>>, fillcolor="#f5f5f5"];
 N2 [label=<<B>新規（未保存）</B><BR/><FONT POINT-SIZE="8.5">isNew ＝ true → isDirty は常に true</FONT>>, fillcolor="#fffde7", color="#c9a400"];
 N1 [label=<<B>読込済</B><BR/><FONT POINT-SIZE="8.5">draft ＝ original・isDirty ＝ false</FONT>>, fillcolor="#e3f2fd", color="#1565c0"];
 N3 [label=<<B>編集中</B><BR/><FONT POINT-SIZE="8.5">draft ≠ original（JSON 比較）<BR/>保存ボタンが赤「保存 ●」</FONT>>, fillcolor="#ffebee", color="#c62828"];
 G [label=<<B>移動の確認</B><BR/><FONT POINT-SIZE="8.5">pending ＝ 保留した操作</FONT>>, shape=diamond, fillcolor="#ede7f6", color="#6a1b9a"];
 Y [label=<<B>黄色表示</B><BR/><FONT POINT-SIZE="8.5">highlight ＝ true<BR/>（編集中のまま）</FONT>>, fillcolor="#fff59d", color="#c9a400"];
 LG [label=<<B>ログイン画面</B><BR/><FONT POINT-SIZE="8.5">user ＝ null・authRequired<BR/>draft・screen・pending は残る</FONT>>, fillcolor="#eceff1"];
 {{rank=same; N2; N1;}}
 N0 -> N1 [label="openReport"]; N0 -> N2 [label="newReport"];
 N1 -> N1 [label="goto・別レコードを開く\\n（確認なし）"];
 N1 -> N3 [label="set・setMany\\nclearSection"]; N2 -> N2 [label="入力"];
 N3 -> N1 [label="save 成功\\n値を全部元に戻す", color="#1565c0", fontcolor="#1565c0"];
 N2 -> N1 [label="save 成功", color="#1565c0", fontcolor="#1565c0"];
 N3 -> G [label="goto・openReport・newReport\\nlogout・changeSettings"]; N2 -> G [style=dashed];
 G -> N1 [label="取消：draft ← original\\n→ 保留の操作を実行"]; G -> N0 [label="取消（新規）：破棄\\n→ 保留の操作", style=dashed];
 G -> Y [label="キャンセル（移動しない）"]; Y -> N1 [label="save 成功", color="#1565c0", fontcolor="#1565c0"]; Y -> G [label="もう一度移動", style=dashed];
 N3 -> N0 [label="開いているレコードを削除\\nサンプル投入（移動確認なし）", color="#c62828", fontcolor="#c62828", style=dashed];
 N1 -> N0 [label="削除・logout・保存先変更", style=dotted];
 N3 -> LG [label="401（どの通信でも）", style=dotted]; LG -> N3 [label="ログイン", style=dotted];
}}''')

DISP = tbl(['状態', '保存ボタン', 'SideNav', '印刷', '変更履歴ボタン', '記録の画面'], [
    ['未選択', '押せない', '「レコード未選択」・記録の画面は押せない', '押せない', '押せない', '一覧から選ぶよう案内'],
    ['新規（未保存）', '赤「保存 ●」', '「新規（未保存）」・入力中・未照合', 'draft を表示', '押せない（保存後に表示）', '入力できる'],
    ['読込済', '青「保存」', 'status・verified・登録履歴', 'draft を表示', '押せる', '入力できる（確定なら読取専用）'],
    ['編集中', '赤「保存 ●」', '入力のある画面に印（has-data）', '<b>未保存の内容</b>で表示', '押せる（保存済みの履歴）', '入力できる'],
    ['黄色表示', '赤「保存 ●」', '同上', '同上', '同上', 'original と違う欄が黄色'],
    ['ログイン画面', '―', '―（画面全体がログイン）', '―', '―', '―'],
])

SAVE = flow(['利用者・画面', 'AppContext.save', 'Adapter', 'サーバー（Remote）'], [
    (0, '「保存」ボタン（TopBar）または Ctrl／⌘＋S'),
    (1, 'draft・original が無い → 何もしない'),
    (1, 'can(\'edit\') なし → トースト「保存する権限がありません（閲覧のみ）」'),
    (1, '患者 ID・氏名・施行日が空 → 「必須項目が未入力です: …」'),
    (1, 'patientChanged ＝ isNew ／ 患者が original と違う'),
    (1, 'r ＝ report ＋ patientRef・updatedAt。history に「保存（画面名）」・利用者名'),
    ('alt', 'patientChanged のときだけ'),
    (2, 'savePatient(p)'),
    (3, 'PUT /patients/:id → 保存後の患者'),
    ('alt', 'いつも'),
    (2, 'saveReport(r)'),
    (3, 'PUT /reports/:id：確定済みの内容変更・版の不一致は 409。変わった項目を監査ログへ'),
    (2, '返却値を normalizeReport'),
    (1, 'loadDraft(返却値, false)：original ＝ draft・isNew ＝ false・highlight ＝ false'),
    (1, 'refresh()：患者・レポート・マスタを並列 → 選択値'),
    (0, 'トースト「保存しました」・保存ボタンが青に戻る'),
    ('note', '失敗：draft・original は変えない。AuthError → 「ログインの有効期限が切れました。ログインしてから、もう一度保存してください（入力内容は残っています）」、それ以外 → 「保存に失敗しました: メッセージ」'),
])

GUARD = flow(['利用者・画面', 'AppContext', '確認ダイアログ'], [
    (0, 'SideNav の画面・前後のレコード、TopBar の一覧・新規・ログアウト・保存先'),
    (1, 'goto（同じ画面なら終了）／openReport／newReport／logout／changeSettings → guard(fn)'),
    ('alt', 'isDirty ＝ false'),
    (1, 'fn() をすぐ実行'),
    ('alt', 'isDirty ＝ true'),
    (1, 'pending ＝ fn（pendingNav ＝ true）'),
    (2, '「変更が有ります。修正を取消して画面を移動しますか？」'),
    (2, '「取消」→ resolvePending(true)'),
    (1, '新規：draft・original を消す ／ 既存：draft ← original。highlight ＝ false → fn()'),
    (2, '「キャンセル」→ resolvePending(false)'),
    (1, 'highlight ＝ true：画面はそのまま、original と違う欄を黄色に'),
])

AUTH = flow(['利用者・画面', 'AppContext', 'RemoteAdapter', 'サーバー'], [
    (2, '通信（保存・読込など）に Bearer トークンを付ける'),
    (3, '期限切れ・無効 → 401'),
    (2, 'onUnauthorized()：セッション削除・token ＝ null → user ＝ null'),
    (2, 'throw AuthError'),
    (0, 'authRequired → ログイン画面だけを描画（draft・screen は残る）'),
    (0, 'ユーザー名・パスワードを入力'),
    (1, 'login → POST /auth/login → token・user を sessionStorage へ'),
    (1, 'authorized が変わり refresh（一覧を取り直す。draft は触らない）'),
    (0, '元の画面と入力内容で再開 → もう一度保存'),
])

ERR = tbl(['応答', 'アダプターの動き', '画面での結果'], [
    ['401（ログイン以外）', 'onUnauthorized → AuthError', '保存：専用メッセージ。refresh：一覧を空にしトーストなし。ログイン画面へ'],
    ['404', 'null を返す（エラーにしない）', 'openReport：「レコードが見つかりません」。GET /options：初期値で表示・保存不可'],
    ['400・403・409・429', 'サーバーの <code>{error}</code> をそのまま', '「保存に失敗しました: 確定済みのため…」など業務のメッセージ'],
    ['5xx ほか', '「サーバーエラー 500: …」', '同じくトースト。draft は残る'],
    ['通信できない', 'fetch の例外（Failed to fetch）', '「保存に失敗しました: Failed to fetch」'],
    ['Local の容量超過', 'write が例外', '「LocalStorage への保存に失敗しました（容量超過の可能性…）」'],
], 'nw')

FSMB = box('① 編集セッションの状態遷移（詳細）', f'<div class="dg" style="height:112mm">{FSM}</div>'
           '<p class="muted">状態は draft・original・isNew・highlight・pending・user の組み合わせで決まる（専用の status 変数は無い）。<b>「保存中」の状態は無い</b></p>')
colA = box('③ 保存（save）の流れ', SAVE)
colB = box('② 状態ごとの画面の表示', DISP) + box('④ 通信エラーのときの状態', ERR)
col3 = box('⑤ 移動の確認（guard → resolvePending）', GUARD) + \
    box('⑥ ログインが切れたとき（401）', AUTH) + \
    box('⑦ 注意と課題', '''<ul>
<li><b>二重送信を防げない</b>：保存中の状態が無く、ボタンは押せたまま。連打や Ctrl+S の繰り返しで同じ保存が重なる</li>
<li><b>患者だけ保存済み</b>：レポートの保存が失敗すると患者は保存済みだが original は古いまま。次の保存で患者をもう一度送る</li>
<li><b>確認なしで消える</b>：開いているレコードの削除・サンプル投入は、未保存の変更があっても移動確認を出さずに draft を消す</li>
<li><b>別の利用者で再ログイン</b>：401 のあと別の利用者でログインしても draft は残り、その利用者の名前で保存できる</li>
<li><b>「全レコード」</b>：filter を先に消してから goto する。移動を「キャンセル」しても絞り込みは消えたまま</li>
<li><b>印刷は未保存の内容</b>：検査報告書は draft を表示する（保存済みとは限らない）</li>
<li>値を元に戻すと isDirty は false に戻る（JSON の比較のため、キーの順が同じ場合）</li></ul>''', 'warn')

body = (f'<div class="wrap" style="grid-template-columns:292mm 1fr"><div class="col">{FSMB}'
        f'<div class="wrap" style="grid-template-columns:1fr 1fr;height:auto">{"<div class=col>"+colA+"</div><div class=col>"+colB+"</div>"}</div></div>'
        f'<div class="col">{col3}</div></div>')
X = '''
.box p, .box li { font-size: 7.9pt !important; line-height: 1.36 !important; } table.t { font-size: 7.3pt; } table.t td, table.t th { padding: .3mm 1mm; line-height: 1.27; }
code { font-size: 6.9pt; } .box h3 { font-size: 10.4pt; }
'''
html = page('FrontEnd 状態管理 詳細② 編集セッションと保存', '未選択・新規・読込済・編集中・移動の確認・黄色表示・ログイン画面の遷移と、保存・移動確認・401 の処理の順番',
            'DV-ST2', body, 'ソース：frontend/src/state/AppContext.tsx（guard・resolvePending・loadDraft・save）、storage/RemoteStorageAdapter.ts（req）、App.tsx、components/layout/TopBar.tsx・SideNav.tsx。概要は 16', CSS + LANES_CSS + X)
print(to_pdf('16-2_FrontEnd状態管理_編集セッションと保存', html))
