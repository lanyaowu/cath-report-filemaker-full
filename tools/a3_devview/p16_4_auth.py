"""DV-ST4 FrontEnd 状態管理 詳細④：起動・認証・保存先・ブラウザ保存・言語・画面内の状態（A3 横）"""
import common
from common import page, to_pdf, dot_svg
from fx import H, tbl, box, CSS, flow, LANES_CSS

common.DATE = '2026-12-04'
C = lambda s: f'<code>{s}</code>'

BOOT = flow(['main.tsx', 'AppProvider', 'Adapter', 'Main（App.tsx）'], [
    (0, '<code>i18n.start(savedLang())</code>：cath.lang を読み、描画の前に翻訳を開始（MutationObserver）'),
    (0, 'createRoot(...).render(&lt;StrictMode&gt;&lt;App /&gt;)'),
    (1, 'settings ＝ loadSettings()：cath.storageSettings ＋ config.js の storageLock（固定が優先）'),
    (1, 'adapter ＝ createAdapter(settings, {token, onUnauthorized, user})'),
    (2, 'Local：cath.seeded が無い／デモの版が違う → サンプルを書き込む'),
    (1, '認証の確認（useEffect）：authChecked ＝ false・user ＝ null・token ＝ null'),
    ('alt', 'Local（デモ）'),
    (1, 'sessionStorage <code>cath.auth:local</code> があり期限内 → user。authChecked ＝ true'),
    ('alt', 'Remote'),
    (1, '<code>cath.auth:&lt;URL&gt;</code> が無い → authChecked ＝ true（未ログイン）'),
    (2, 'ある → token を戻して <code>GET /auth/me</code> → user（失敗は無視）→ authChecked ＝ true'),
    ('alt', 'その後'),
    (3, 'authChecked 前：通常の画面（一覧は空）。authRequired → ログイン画面だけ'),
    (1, 'user が入ると authorized → refresh：患者・レポート・マスタ・選択値を読む'),
    (3, '一覧画面（screen ＝ list）。draft は無し'),
])

AUTHFSM = dot_svg(f'''digraph G {{ {H} rankdir=LR; ranksep=0.9; nodesep=0.6; node [fontsize=11]; edge [fontsize=9.5];
 K [label=<<B>確認中</B><BR/><FONT POINT-SIZE="9">authChecked ＝ false</FONT>>, fillcolor="#f5f5f5"];
 N [label=<<B>未ログイン</B><BR/><FONT POINT-SIZE="9">ログイン画面</FONT>>, fillcolor="#eceff1"];
 Y [label=<<B>ログイン中</B><BR/><FONT POINT-SIZE="9">user あり</FONT>>, fillcolor="#e8f5e9", color="#2e7d32"];
 K -> N [label="なし"]; K -> Y [label="あり"]; N -> Y [label="login"];
 Y -> N [label="401・logout", style=dashed];
}}''')
AUTHT = tbl(['今', 'きっかけ', '次', '状態の変化'], [
    ['確認中', '保存済みセッションが無い・期限切れ・/auth/me 失敗', '未ログイン', 'authChecked ＝ true・user ＝ null'],
    ['確認中', '保存済みセッションあり（Remote は /auth/me 成功）', 'ログイン中', 'user ・token を戻す'],
    ['未ログイン', 'login 成功', 'ログイン中', 'token・user を sessionStorage へ（Local は 8 時間）→ refresh'],
    ['未ログイン', 'login 失敗', '未ログイン', 'ログイン画面に「ユーザー名またはパスワードが違います」'],
    ['ログイン中', '401（どの通信でも）', '未ログイン', 'セッション・token・user を消す。<b>draft・screen は残す</b>'],
    ['ログイン中', 'logout（移動確認つき）', '未ログイン', 'サーバーへ通知・セッション・draft・patients・reports を消して一覧へ'],
    ['どれでも', '保存先の変更（changeSettings）', '確認中', 'adapter を作り直し、認証の確認からやり直す'],
], 'at')
KEYS = tbl(['キー', '場所', '中身', '書く', '消す・寿命'], [
    [C('cath.auth:&lt;URL&gt;'), 'session', '{ token, expiresAt, user }', 'Remote の login', '401・logout・読込時に期限切れ。タブを閉じると消える'],
    [C('cath.auth:local'), 'session', '{ token:"local", 8 時間, user }', 'Local の login', 'logout・期限切れ。タブを閉じると消える'],
    [C('cath.storageSettings'), 'local', '{ kind, remoteUrl }', 'changeSettings', '残る（storageLock があればそちらが優先）'],
    [C('cath.lang'), 'local', 'ja ／ en ／ zh-CN', 'setLang', '残る'],
    [C('cath.patients・reports・masters'), 'local', 'Local 版の全データ（画像は dataURL）', 'LocalStorageAdapter', '残る。容量超過で保存エラー'],
    [C('cath.optionMasters'), 'local', 'Local 版の選択値マスタ', 'saveOptionCategory', '残る'],
    [C('cath.audit'), 'local', 'Local 版の監査ログ', '保存・削除・ログインなど', '最大 2,000 件（古いものから消す）'],
    [C('cath.seeded'), 'local', 'サンプルの版', 'seed', 'デモの版が変わると再投入'],
], 'nw')

LR = tbl(['', 'Local（デモ）', 'Remote（本番）'], [
    ['ログイン', 'ブラウザ内で照合（users.json の PBKDF2）', 'POST /auth/login → Bearer トークン'],
    ['権限の最終判断', 'ブラウザ（can）だけ', 'サーバー（403）'],
    ['データ', 'localStorage（この端末・このブラウザだけ）', 'サーバー（MongoDB など）'],
    ['監査ログ', 'cath.audit（2,000 件まで）', 'サーバー（消さない）'],
    ['選択値マスタ', '常に保存できる', 'GET /options が 404 → 初期値で表示・保存不可'],
    ['401', '起きない', 'ログイン画面へ（draft は残る）'],
])

SWITCH = flow(['SettingsDialog', 'AppContext'], [
    (0, 'ダイアログ内の useState <code>s</code> で保存先・URL を編集（接続確認 ping は GET /health）'),
    (0, '「適用」→ <code>changeSettings(s)</code>'),
    (1, 'guard（未保存の変更があれば移動確認）'),
    (1, 'saveSettings（storageLock を適用して保存）→ settings 更新 → draft・original・isNew を消して一覧へ'),
    (1, 'adapter を作り直す → 認証の確認からやり直し（Remote は URL ごとにセッションが別）'),
    (1, 'ログイン後に refresh（新しい保存先のデータ）'),
])

LOCAL = tbl(['部品', '状態（useState）', '初期値', '消えるとき'], [
    ['CathRecord／LabsPanel', 'tab・sub（検査のタブ）', "'adm'・'chem'", '画面を移ると初期に戻る'],
    ['CathRecord／SidePanels', 'dlg（前回からコピー）', 'false', '同上'],
    ['CagLvgScreen', 'tab（CAG／LVG）', "'cag'", '同上'],
    ['PciScreen', 'tab・master', "'basic'・false", '同上'],
    ['Pci／ReferenceTab・SearchTab・AmiTab', 'tab・idx・sheet', "'type'・'0'・false", 'PCI のタブを移ると初期'],
    ['PressureIvusScreen', 'tabSel（PW／Lesion n）', "'pw'", '画面を移ると初期'],
    ['ConferenceScreen・MaceScreen', 'tab・tabSel', "'basic'・'0'", '同上'],
    ['PcpsScreen', 'sheet', 'false', '同上'],
    ['ImagesScreen', 'sel・cat・viewer', '0・\'\'・null', '同上'],
    ['TopBar・SideNav', 'dlg・showHist', "''・false", 'ダイアログを閉じるまで'],
    ['NewReportDialog・SettingsDialog', 'q ／ s・ping', "''／app.settings・''", '閉じると消える'],
    ['MasterDialog・OptionMasterDialog', 'm・tab ／ code・edit・q', 'app の値の写し', '閉じると消える（保存しない限り反映なし）'],
    ['AuditDialog・ReportHistoryDialog', '条件・結果・開閉・エラー', '過去 30 日 ほか', '閉じると消える'],
    ['LoginScreen', 'username・password・error・busy・settings', "''", 'ログインで消える'],
    ['Toast', 'show（ok 2.2 秒・err 5 秒）', 'true', 'id（Date.now）が変わると再表示'],
    ['useLang（i18n）', 'l（今の言語）', 'i18n.lang', 'setLang で listeners が更新'],
], 'nw')

col1 = box('① 起動の順番', BOOT) + box('② 認証の状態', f'<div class="dg" style="height:34mm">{AUTHFSM}</div>' + AUTHT)
col2 = box('③ ブラウザに保存するもの（session ＝ sessionStorage、local ＝ localStorage）', KEYS) + \
    box('④ Local と Remote の違い', LR) + box('⑤ 保存先の切替', SWITCH + '<p class="muted">config.js の storageLock を設定すると保存先は固定（本番は remote に固定）。ダイアログで変えても固定値が優先</p>')
col3 = box('⑥ 画面内の状態（AppContext 以外の useState 42 か所）', LOCAL +
           '<p class="muted">ui.tsx の useTab（タブ用の useState）は定義だけで未使用。画面内の状態は URL・保存に出ないため、再読込・画面移動で消える。逆に、同じ画面のまま前後のレコードへ移ると（部品が作り直されないため）タブなどの選択は残る</p>') + \
    box('⑦ 言語の状態（Context ではない）', '''<ul>
<li>i18n モジュールの変数（i18n.lang）と listeners の Set。<code>setLang</code> → cath.lang に保存 → 翻訳を切替 → listeners が useLang を再描画</li>
<li>画面の文字は DOM を直接置き換える（MutationObserver が React の再描画も追う）。React の状態は日本語のまま</li>
<li>CSV の見出し・ダウンロード名は <code>t()</code>、選択値マスタの見本は <code>tIn(lang, s)</code></li></ul>''') + \
    box('注意と課題', '''<ul>
<li>Local 版のログインは体験用。端末内のデータは守れない（本番は Remote に固定）</li>
<li>Remote のセッションは URL ごと。保存先を切り替えるとログインし直し</li>
<li>logout は patients・reports を消すが masters・選択値は残す（次のログインで読み直し）</li>
<li>タブを閉じるとログインは消えるが、Local 版のデータは端末に残る</li></ul>''', 'warn')

body = f'<div class="wrap" style="grid-template-columns:128mm 140mm 1fr"><div class="col">{col1}</div><div class="col">{col2}</div><div class="col">{col3}</div></div>'
X = '''
.box p, .box li { font-size: 7.9pt !important; line-height: 1.36 !important; } table.t { font-size: 7.2pt; } table.t td, table.t th { padding: .3mm 1mm; line-height: 1.26; }
code { font-size: 6.9pt; } .box h3 { font-size: 10.4pt; } table.flow td.who, table.flow th.who { width: 19mm; } .at td:nth-child(1), .at td:nth-child(3) { white-space: nowrap; }
'''
html = page('FrontEnd 状態管理 詳細④ 認証・保存先・画面内の状態', '起動の順番・ログインの状態・ブラウザに保存するキー・Local と Remote・保存先の切替・画面ごとの状態・言語',
            'DV-ST4', body, 'ソース：frontend/src/main.tsx・App.tsx、state/AppContext.tsx、auth/session.ts・localAuth.ts、storage/index.ts・LocalStorageAdapter.ts・RemoteStorageAdapter.ts、i18n/index.tsx、screens・components（useState）。概要は 16', CSS + LANES_CSS + X)
print(to_pdf('16-4_FrontEnd状態管理_認証・保存先・画面内の状態', html))
