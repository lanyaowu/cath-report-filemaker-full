from common import page, to_pdf, dot_svg, F

# ================= 4a 概念図：設計の考え方 =================
CSS_A = '''
.g { height: 100%; display: grid; grid-template-columns: 1fr 1fr 1fr; grid-template-rows: 1fr 1.05fr 1fr; gap: 3mm; }
.cc { border: 1.3px solid #9fa8da; border-radius: 2.5mm; background: #fff; padding: 3mm 3.5mm; display: flex; flex-direction: column; gap: 1.5mm; justify-content: center; }
.cc h3 { margin: 0 0 .8mm; font-size: 12.5pt; color: #283593; display: flex; align-items: baseline; gap: 2mm; }
.cc h3 .no { flex: none; width: 6mm; height: 6mm; border-radius: 50%; background: #283593; color: #fff; font-size: 9pt; display: inline-flex; align-items: center; justify-content: center; }
.cc .w { font-size: 10.2pt; line-height: 1.55; }
.cc .w b { color: #1a237e; }
.cc .row { display: grid; grid-template-columns: 13mm 1fr; gap: 1mm 1.5mm; font-size: 9.4pt; line-height: 1.5; }
.cc .row .k { color: #fff; background: #7986cb; border-radius: .8mm; text-align: center; font-size: 7.4pt; font-weight: 700; height: fit-content; padding: .2mm 0; }
.cc .row .k.why { background: #43a047; } .cc .row .k.cost { background: #e53935; } .cc .row .k.where { background: #546e7a; }
.center { border: 2.5px solid #283593; background: #eef0fb; display: flex; flex-direction: column; justify-content: center; text-align: center; border-radius: 4mm; padding: 3mm 4mm; }
.center .big { font-size: 15pt; font-weight: 700; color: #1a237e; }
.center pre { text-align: left; margin-top: 2mm; font-size: 9pt; }
.center p { font-size: 10.5pt; margin: 1mm 0 0; line-height: 1.5; }
'''


def card(no, title, what, why, cost, where, test=''):
    return f'''<div class="cc"><h3><span class="no">{no}</span>{title}</h3><div class="w">{what}</div>
<div class="row"><span class="k why">理由</span><span>{why}</span><span class="k cost">代償</span><span>{cost}</span><span class="k where">場所</span><span class="mono" style="background:none;font-size:8.4pt">{where}</span><span class="k" style="background:#8e24aa">テスト</span><span>{test}</span></div></div>'''


cards = [
    card(1, '1 検査 ＝ 1 文書', '9 セクションを丸ごと 1 つの JSON（CathReport）に持ち、MongoDB に 1 文書で保存。患者は別文書で <b>patientRef</b> で参照。',
         '紙の様式と同じ単位で読み書き・確定・監査ができる。項目追加でテーブル設計が要らない', '病変などの横断検索・集計は文書を開いて行う。文書が大きい（画像を含む）', 'types/model.ts・db.ts', 'なし（文書の構造は型と normalizeReport のテストで間接的に確認）'),
    card(2, 'パスで結ぶフォーム', '入力部品は <code>path</code> だけを受け取り、<b>useField</b> が値・変更・参照表示・確定ロックを判定。<code>Scope</code> で相対パス。',
         '1,000 を超える項目を、状態の受け渡しのコードなしで画面に置ける', 'パスは文字列のため、型の誤りがコンパイル時に分からない', 'form/FormContext.tsx・fields.tsx', 'FE-MOD-01（パス操作）・FE-MOD-06（主画面）。useField 自体は未テスト'),
    card(3, '写し（draft）で編集', '画面は <b>draft</b> を編集し、保存済み <b>original</b> と <code>deepEqual</code> で比べる。遷移は <code>guard</code> で確認。',
         '保存まで DB を変えない。入力を失わない。変更の有無が 1 つの式で決まる', '大きな文書の深い比較を描画ごとに行う。2 画面同時編集は 409 で後勝ちを防ぐだけ', 'state/AppContext.tsx', 'FE-MOD-05（deepEqual）。guard・save の流れは未テスト'),
    card(4, '読込時に整える', '<b>normalizeReport</b> が既定値と合成し、繰り返しを可変長に、旧形式を移行する。',
         'DB の移行スクリプトなしで項目を足せる。古いデータも開ける', '整形の規則が積み上がる（テストで守る）。DB 上の旧形式は残る', 'model/defaults.ts', 'FE-MOD-02・03、FE-LST-03〜08、FE-CLN-07'),
    card(6, '規則はサーバーで強制', '権限・確定ロック・履歴・version は <b>rules.ts</b> で強制。画面の判定（can・readOnly）は表示のため。',
         '画面を経由しない API 呼び出しでも記録が守られる', '同じ権限表が画面とサーバーに 2 つある（テストで一致を確認）', 'rules.ts・security.ts・auth/permissions.ts', 'BE-RUL-01〜06・BE-SEC-04・FE-MOD-07（表の一致）'),
    card(7, '選択肢はデータ', '選択肢を選択値マスタ（40 カテゴリ）で管理し、レポートには<b>コード</b>を保存。表示名・言語・使用停止は後から変えられる。',
         '施設ごとの選択肢をビルドなしで変えられる。過去の値を壊さない', '報告書はコードのまま印刷（表示名への置換は未対応）', 'model/optionMaster.ts・options.ts', 'FE-OPT-01〜12・BE-OPT-01〜07・FE-I18-05〜07'),
    card(8, '保存先の差し替え', '<b>StorageAdapter</b> を Local Storage（デモ）と REST（本番）で実装。config.js の storageLock で固定。',
         'サーバー無しのデモと本番を同じ画面のコードで動かせる', 'Local 版は同時更新・権限の強制が弱い（デモ専用）', 'storage/', '未テスト'),
    card(9, '監査は差分で', '保存前後の JSON を平坦化して比べ、<b>変わった項目</b>（パス・前・後）を audit_log に追記。',
         '画面ごとにログのコードを書かずに、全項目の変更を残せる', '差分の規則が画面とサーバーに 2 つ。値は 200 文字・1,000 件で切る', 'audit/diff.ts・auditDiff.ts', 'FE-AUD-01〜06（画面側のみ。auditDiff.ts は未テスト）'),
]
center = '''<div class="center"><div class="big">⑤ 設計の中心</div>
<p>「1 検査の文書」を、<b>写し</b>として<b>パス</b>で編集し、<b>保存時にサーバーが規則を強制</b>して、<b>差分を監査</b>する。</p>
<pre>CathReport ─ normalize ─▶ Draft ─ useField(path) ─▶ 画面
     ▲                       │ save()
     └── loadDraft ◀── API ◀─┘ rules.ts ▶ MongoDB ▶ audit_log</pre>
<p style="font-size:8.3pt;color:#4a5d66">⑩ 翻訳は画面の日本語を辞書で置き換える方式（i18n/translator.ts）。コードは日本語のまま書ける代わりに、辞書の抜けは実行時まで分からない（テストで件数・形を確認）。</p></div>'''

body_a = '<div class="g">' + ''.join(cards[:3]) + cards[3] + center + cards[4] + ''.join(cards[5:]) + '</div>'
html_a = page('システム全体の概念図', '実装を形づくる 10 の設計の考え方：何を・なぜ選び、何を代償にし、どこに実装したか', 'DV-SC', body_a,
              '「代償」は設計上のトレードオフと現時点の制約。番号は相互参照のための通し番号。', CSS_A)
print(to_pdf('04a_システム全体の概念図_開発者', html_a))

# ================= 4b 構造図：実行時・配置・リポジトリ =================
H = f'''graph [fontname="{F}", fontsize=11, bgcolor="transparent", nodesep=0.3, ranksep=0.5, newrank=true];
 node [fontname="{F}", fontsize=9.5, shape=box, style="rounded,filled", fillcolor="#ffffff", color="#7986cb", margin="0.12,0.05"];
 edge [fontname="{F}", fontsize=8.5, color="#5d6b86", fontcolor="#283593", arrowsize=0.65];'''

RUN = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.4;
 subgraph cluster_dev {{ label=<<B>開発</B>>; style="rounded,filled"; fillcolor="#f5f6fb"; color="#9fa8da";
   vd [label=<<B>Vite 開発サーバー</B><BR/>localhost:5173<BR/><FONT POINT-SIZE="8">/api を API_TARGET（既定 :8080）へ転送</FONT>>, fillcolor="#e3f2fd"];
   td [label=<<B>tsx watch src/server.ts</B><BR/>:8080<BR/><FONT POINT-SIZE="8">CORS_ORIGIN 既定 :5173</FONT>>, fillcolor="#e8f5e9", color="#66bb6a"];
   md [label=<<B>MongoDB 7</B><BR/>docker compose（:27017）>, shape=cylinder, fillcolor="#e8f5e9", color="#66bb6a"];
   vd -> td [label="/api"]; td -> md; }}
 subgraph cluster_prod {{ label=<<B>本番</B>>; style="rounded,filled"; fillcolor="#f5f6fb"; color="#9fa8da";
   br [label=<<B>ブラウザ</B><BR/><FONT POINT-SIZE="8">sessionStorage：cath.auth:URL<BR/>localStorage：cath.storageSettings・cath.lang</FONT>>, fillcolor="#fff8e1", color="#c9a227"];
   ws [label=<<B>静的ファイル</B><BR/>frontend/dist ＋ config.js<BR/><FONT POINT-SIZE="8">storageLock: 'remote'</FONT>>, fillcolor="#e3f2fd"];
   np [label=<<B>node dist/server.js</B><BR/><FONT POINT-SIZE="8">環境変数（AUTH_SECRET・TLS_*・<BR/>MONGODB_URI・AUTH_USERS_FILE…）</FONT>>, fillcolor="#e8f5e9", color="#66bb6a"];
   uf [label=<<B>users.json</B><BR/><FONT POINT-SIZE="8">利用者・役割・ハッシュ</FONT>>, shape=note, fillcolor="#fffde7", color="#c9b458"];
   mp [label=<<B>MongoDB</B><BR/><FONT POINT-SIZE="8">6 コレクション</FONT>>, shape=cylinder, fillcolor="#e8f5e9", color="#66bb6a"];
   bk [label=<<B>mongo_backup.sh</B><BR/><FONT POINT-SIZE="8">mongodump・KEEP_DAYS 既定 30</FONT>>, shape=component, fillcolor="#f3e5f5", color="#8e24aa"];
   br -> ws [label="HTML/JS"]; br -> np [label="HTTP(S)/JSON /api\\nBearer トークン", color="#c9772e", fontcolor="#c9772e"]; np -> uf [style=dashed, label="起動時"]; np -> mp; bk -> mp [style=dashed]; }}
 subgraph cluster_demo {{ label=<<B>デモ</B>>; style="rounded,filled"; fillcolor="#f5f6fb"; color="#9fa8da";
   dm [label=<<B>demo/cath-report-demo.html</B><BR/><FONT POINT-SIZE="8">1 ファイル。tools/demo/build-demo.mjs が<BR/>同じソースを mini-react.js で動かす</FONT>>, fillcolor="#e3f2fd"];
   ls [label=<<B>Local Storage</B><BR/><FONT POINT-SIZE="8">cath.patients・reports・masters<BR/>optionMasters・audit・seeded</FONT>>, shape=cylinder, fillcolor="#fdf1e2", color="#d08a3a"];
   dm -> ls; }}
}}''')

CSS_B = '''
.g { height: 100%; display: grid; grid-template-columns: 1.35fr 1fr; grid-template-rows: 0.9fr 1.2fr; gap: 3.5mm; }
.run { grid-column: 1 / span 2; }
pre.tree { font-size: 7.9pt; line-height: 1.38; margin: 0; flex: 1; }
'''
TREE = '''<table class="t" style="font-size:8pt"><tr><td style="padding-left:1.5mm" class="mono">cathreport/</td><td></td></tr><tr><td style="padding-left:6.5mm" class="mono">frontend/</td><td>画面（React 18・TypeScript・Vite）</td></tr><tr><td style="padding-left:11.5mm" class="mono">public/config.js</td><td>実行時の設定（ビルド不要で変更）</td></tr><tr><td style="padding-left:11.5mm" class="mono">src/</td><td>72 ファイル・10,251 行</td></tr><tr><td style="padding-left:16.5mm" class="mono">main.tsx・App.tsx</td><td>起動・骨組み</td></tr><tr><td style="padding-left:16.5mm" class="mono">state/・form/</td><td>アプリ状態・フォーム基盤</td></tr><tr><td style="padding-left:16.5mm" class="mono">storage/</td><td>保存先アダプター</td></tr><tr><td style="padding-left:16.5mm" class="mono">types/・model/・constants/・utils/</td><td>ドメイン（React 非依存）</td></tr><tr><td style="padding-left:16.5mm" class="mono">screens/・components/</td><td>画面・部品・ダイアログ・帳票</td></tr><tr><td style="padding-left:16.5mm" class="mono">auth/・audit/・i18n/</td><td>権限・監査・多言語</td></tr><tr><td style="padding-left:16.5mm" class="mono">data/</td><td>デモ用データ（sample-data と同じ内容）</td></tr><tr><td style="padding-left:11.5mm" class="mono">test/</td><td>単体テスト 54 件（tsconfig.test.json）</td></tr><tr><td style="padding-left:11.5mm" class="mono">vite.config.ts</td><td>開発サーバー :5173、/api を転送</td></tr><tr><td style="padding-left:6.5mm" class="mono">backend-node/</td><td>サーバー（Node.js・Express・MongoDB）</td></tr><tr><td style="padding-left:11.5mm" class="mono">src/</td><td>10 ファイル・973 行</td></tr><tr><td style="padding-left:11.5mm" class="mono">test/</td><td>単体テスト 18 件（register.mjs）</td></tr><tr><td style="padding-left:6.5mm" class="mono">sample-data/</td><td>初期データ・users.json・option-masters.json・画像</td></tr><tr><td style="padding-left:6.5mm" class="mono">demo/</td><td>デモ HTML・画面イメージ集</td></tr><tr><td style="padding-left:6.5mm" class="mono">tools/</td><td>demo・backup・auth・i18n・migrate・devdoc・a3_clinical ほか</td></tr><tr><td style="padding-left:6.5mm" class="mono">docs/</td><td>A3 図・開発資料・入力項目一覧</td></tr><tr><td style="padding-left:6.5mm" class="mono">docker-compose.yml</td><td>MongoDB 7</td></tr></table>'''

body_b = f'''<div class="g">
<div class="panel run"><h2>A．実行時の構造（開発・本番・デモ）</h2><div class="fig">{RUN}</div></div>
<div class="panel"><h2>B．リポジトリの構造</h2>{TREE}</div>
<div class="panel" style="gap:2mm"><h2>C．ビルド・配布物と設定</h2>
  <table class="t"><tr><th>配布物</th><th>作り方</th><th>設定</th></tr>
    <tr><td>frontend/dist</td><td><code>npm run build</code>（tsc＋vite）</td><td>public/config.js（storageLock・remoteUrl）</td></tr>
    <tr><td>backend-node/dist</td><td><code>npm run build</code>（tsc）</td><td>環境変数 14＋TRUST_PROXY、users.json</td></tr>
    <tr><td>デモ HTML</td><td><code>node tools/demo/build-demo.mjs</code></td><td>Local Storage 固定・サンプル入り</td></tr>
    <tr><td>Thymeleaf 版辞書</td><td><code>tools/i18n/build-tl.mjs</code></td><td>translator.ts から変換</td></tr></table>
  <div class="box"><h4>本番で必ず行う設定</h4><ul>
    <li>config.js：<code>storageLock: 'remote'</code>（端末に患者情報を残さない）</li>
    <li>AUTH_SECRET（未設定は再起動で全員ログアウト）・AUTH_USERS_FILE の差し替え</li>
    <li>SEED_ON_STARTUP=false・ALLOW_SEED_API=false（既定）・HTTPS（TLS_* かプロキシ）</li>
    <li>mongo_backup.sh の定期実行と復元の確認</li></ul></div>
  <div class="box"><h4>構造上の注意</h4><ul>
    <li>tools/backup に PostgreSQL 用（pg_backup.sh・pg_restore.sh）が残る（現在のサーバーは MongoDB のみ）</li>
    <li>frontend/src/data と sample-data に同じ JSON（5 ファイル）を 2 か所で持つ。自動では一致を確かめていない（FrontEnd のテストは frontend 側の option-masters.json を定義と照合）</li></ul></div>
</div></div>'''
html_b = page('システム全体の構造図', '開発・本番・デモの実行時の構成、リポジトリの構成、配布物と設定', 'DV-SS', body_b,
              'ポート・環境変数・スクリプト名は vite.config.ts・backend-node/src/config.ts・server.ts・tools/ のもの。', CSS_B)
print(to_pdf('04b_システム全体の構造図_開発者', html_b))
