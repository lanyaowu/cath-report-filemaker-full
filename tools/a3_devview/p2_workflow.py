from common import page, to_pdf, dot_svg, F

H = f'''graph [fontname="{F}", fontsize=11, bgcolor="transparent", nodesep=0.35, ranksep=0.45, pad=0.05];
 node [fontname="{F}", fontsize=10.5, shape=box, style="rounded,filled", fillcolor="#eef0fb", color="#5c6bc0", penwidth=1.3, margin="0.14,0.06"];
 edge [fontname="{F}", fontsize=9, color="#5d6b86", fontcolor="#283593", arrowsize=0.7];'''

EDIT = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.55; nodesep=0.6;
 s0 [label="", shape=circle, width=0.18, style=filled, fillcolor="#283593"];
 none [label=<<B>未選択</B><BR/><FONT POINT-SIZE="8.5">draft = null</FONT>>];
 clean [label=<<B>読込済（変更なし）</B><BR/><FONT POINT-SIZE="8.5">isDirty = false</FONT>>, fillcolor="#e8f5e9", color="#43a047"];
 dirty [label=<<B>編集中（未保存）</B><BR/><FONT POINT-SIZE="8.5">isDirty = true・保存ボタン ●</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
 pend [label=<<B>遷移の確認</B><BR/><FONT POINT-SIZE="8.5">pending = fn</FONT>>, fillcolor="#fffde7", color="#c9a227"];
 hl [label=<<B>編集中＋黄色表示</B><BR/><FONT POINT-SIZE="8.5">highlight = true</FONT>>, fillcolor="#fff8c4", color="#c9a227"];
 newd [label=<<B>新規（未保存）</B><BR/><FONT POINT-SIZE="8.5">isNew = true → 常に isDirty</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
 s0 -> none;
 none -> clean [label="openReport → loadDraft"];
 none -> newd [label="newReport"];
 clean -> dirty [label="form.set"];
 dirty -> clean [label="save() 成功\\nloadDraft(返却値)"];
 newd -> clean [label="save() 成功"];
 dirty -> dirty [label="save() 失敗\\n400/403/409"];
 dirty -> pend [label="guard(遷移)"];
 newd -> pend [label="guard(遷移)"];
 pend -> clean [label="取消：draft = original\\n→ fn()"];
 pend -> none [label="取消（新規）：破棄 → fn()"];
 pend -> hl [label="キャンセル"];
 hl -> pend [label="guard"];
 hl -> clean [label="save() 成功"];
 clean -> clean [label="guard → そのまま fn()"];
}}''')

AUTH = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.5; nodesep=0.9;
 a0 [label=<<B>確認中</B><BR/><FONT POINT-SIZE="8.5">authChecked = false</FONT>>];
 a1 [label=<<B>未ログイン</B><BR/><FONT POINT-SIZE="8.5">authRequired → LoginScreen</FONT>>, fillcolor="#ffebee", color="#e53935"];
 a2 [label=<<B>ログイン済</B><BR/><FONT POINT-SIZE="8.5">user・tokenRef・sessionStorage</FONT>>, fillcolor="#e8f5e9", color="#43a047"];
 a0 -> a2 [label="session あり → me() 成功"];
 a0 -> a1 [label="session なし／me() 失敗"];
 a1 -> a2 [label="login()：200 トークン"];
 a1 -> a1 [label="失敗\\n401／429", dir=back];
 a2 -> a1 [label="401（期限 480 分・鍵変更）\\ndraft は保持"];
 a2 -> a1 [label="logout()"];
}}''')

LIFE = dot_svg(f'''digraph G {{ {H} rankdir=LR; nodesep=0.5;
 r0 [label="", shape=circle, width=0.16, style=filled, fillcolor="#283593"];
 r1 [label=<<B>入力中</B><BR/><FONT POINT-SIZE="8.5">readOnly = !can(edit)</FONT>>];
 r2 [label=<<B>確定</B><BR/><FONT POINT-SIZE="8.5">readOnly（UNLOCKED 3 項目を除く）</FONT>>, fillcolor="#e8f5e9", color="#43a047"];
 r0 -> r1 [label="POST（新規）"];
 r1 -> r1 [label="PUT：edit"];
 r1 -> r2 [label="status 変更＋PUT\\nconfirm 権限（403）"];
 r2 -> r1 [label="確定解除＋PUT\\nconfirm 権限"];
 r2 -> r2 [label="内容の変更 → 409\\n照合・登録者は可"];
}}''')

DEV = dot_svg(f'''digraph G {{ {H} rankdir=LR; nodesep=0.22; ranksep=0.32;
 node [fillcolor="#f3f4fb"];
 d1 [label=<<B>① 変更</B><BR/><FONT POINT-SIZE="8.5">types → constants<BR/>→ defaults → 画面</FONT>>];
 d2 [label=<<B>② 型チェック</B><BR/><FONT POINT-SIZE="8.5">npm run typecheck<BR/>（frontend）</FONT>>];
 d3 [label=<<B>③ 単体テスト</B><BR/><FONT POINT-SIZE="8.5">npm test<BR/>front 54・back 18</FONT>>];
 d4 [label=<<B>④ 動作確認</B><BR/><FONT POINT-SIZE="8.5">npm run dev（5173）<BR/>＋ backend（8080）</FONT>>];
 d5 [label=<<B>⑤ ビルド</B><BR/><FONT POINT-SIZE="8.5">vite build（dist）<BR/>tsc（backend dist）</FONT>>];
 d6 [label=<<B>⑥ デモ・画面イメージ</B><BR/><FONT POINT-SIZE="8.5">tools/demo/build-demo.mjs<BR/>screenshots.py</FONT>>];
 d7 [label=<<B>⑦ 資料・記録</B><BR/><FONT POINT-SIZE="8.5">README・資料の再生成<BR/>Change.log</FONT>>];
 d1 -> d2 -> d3 -> d4 -> d5 -> d6 -> d7;
 d3 -> d1 [label="失敗", style=dashed, color="#e53935", fontcolor="#e53935", constraint=false];
}}''')

CSS = '''
.g { height: 100%; display: grid; grid-template-columns: 1.35fr 1fr; grid-template-rows: 1.25fr 1fr auto; gap: 3.5mm; }
.a { grid-row: 1 / span 2; }
.dev { grid-column: 1 / span 2; }
.note { font-size: 8.3pt; color: #4a5d66; line-height: 1.45; margin-top: 1mm; }
'''

body = f'''<div class="g">
<div class="panel a"><h2>A．編集セッションの状態（state/AppContext.tsx）</h2><div class="fig">{EDIT}</div>
  <div class="note"><b>isDirty</b> = <code>isNew || !deepEqual(draft, original)</code>。未保存のままタブを閉じると <code>beforeunload</code> で警告。<b>guard(fn)</b> は openReport・newReport・goto（画面の切替）・changeSettings の遷移を包む。<b>黄色表示</b>は highlight = true（キャンセル後）のときだけ <code>useField.changed</code> が true になる。確認ダイアログに「保存して移動」は無い。</div></div>
<div class="panel"><h2>B．認証の状態（AppContext・RemoteStorageAdapter）</h2><div class="fig">{AUTH}</div>
  <div class="note">トークンは <code>tokenRef</code>（アダプターが毎回参照）と sessionStorage（<code>cath.auth:保存先URL</code>）。Local Storage 版もデモ利用者でログインが必要。401 は <code>AuthError</code> → <code>onUnauthorized</code>。ログインに 5 回失敗すると 15 分ロック（429）。</div></div>
<div class="panel"><h2>C．レポートの状態（rules.ts で強制）</h2><div class="fig">{LIFE}</div>
  <div class="note">状態・照合の切替は draft の値の変更で、<b>保存（PUT）して初めてサーバーが検査</b>する。照合（verified）は別の軸で verify 権限。UNLOCKED＝status・verified・header.registrant。</div></div>
<div class="panel dev"><h2>D．開発の作業の流れ（変更 → 確認 → 配布物・資料）</h2><div class="fig" style="height:30mm">{DEV}</div>
  <div class="note">FrontEnd の <code>npm test</code> は TypeScript 5.9.3 では tsconfig.test.json の設定（commonjs＋bundler）で止まる。<code>--moduleResolution node10</code> を付けるか設定を直す。規則を変えたら FrontEnd と BackEnd の両方（権限表・選択値の入力チェック・監査の差分）とテストを直す。</div></div>
</div>'''

html = page('ワークフロー図', '画面の内部状態の遷移（編集・認証・レポート）と、開発の作業の流れ', 'DV-WF', body,
            '状態名は説明のための呼び名。実装上の変数（draft・original・isNew・pending・highlight・user・authChecked）を併記。', CSS)
print(to_pdf('02_ワークフロー図_開発者', html))
