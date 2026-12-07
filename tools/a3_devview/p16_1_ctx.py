"""DV-ST1 FrontEnd 状態管理 詳細①：AppContext の状態・派生値・公開 API（A3 横）"""
import common
from common import page, to_pdf, dot_svg
from fx import H, tbl, box, tag, CSS

common.DATE = '2026-12-04'

C = lambda s: f'<code>{s}</code>'

# ① state / ref の全件
ST = [
    ('settings', 'StorageSettings', 'loadSettings()（cath.storageSettings ＋ storageLock）', 'changeSettings', 'adapter・TopBar・SettingsDialog'),
    ('tokenRef', 'ref&lt;string|null&gt;', 'null', 'login・auth 効果・401・logout', 'adapter.req（毎回 token() で読む）'),
    ('user ／ userRef', 'AuthUser|null', 'null', 'login・auth 効果・401・logout', 'can・authRequired・save の記録者・Local 監査'),
    ('authChecked', 'boolean', 'false', 'auth 効果（開始で false、確認後 true）', 'authRequired'),
    ('onUnauthorized', 'ref&lt;fn&gt;', '毎描画で再設定', '―', 'adapter が 401 で呼ぶ'),
    ('patients', 'Patient[]', '[]', 'refresh・logout（[]）', 'patientOf・一覧・新規ダイアログ'),
    ('reports', 'CathReport[]', '[]', 'refresh・logout（[]）', 'filteredReports・集計'),
    ('masters', 'Masters', 'DEFAULT_MASTERS', 'refresh・saveMasters', '登録者・医師の選択肢'),
    ('optionCategories', 'OptionCategory[]', 'defaultOptionCategories()', 'refresh・saveOptionCategory', 'optionMap → OptionsProvider'),
    ('optionMastersSupported', 'boolean', 'true', 'refresh（サーバーが 404 なら false）', '選択値ダイアログ'),
    ('loading', 'boolean', 'false', 'refresh の前後', '一覧の読込表示'),
    ('screen', 'ScreenKey（12 種）', "'list'", 'goto・openReport・newReport・delete 等', 'Main の描画・form.screen・保存の履歴名'),
    ('original', 'Draft|null', 'null', 'loadDraft・取消（新規）・削除・切替', 'isDirty・useField.orig・save の患者差分'),
    ('draft', 'Draft|null', 'null', 'loadDraft・form.set／setMany・取消・clearSection', 'form.value・SideNav・印刷'),
    ('isNew', 'boolean', 'false', 'loadDraft・取消（新規）', 'isDirty・save（患者を必ず保存）・履歴ボタン'),
    ('highlight', 'boolean', 'false', 'resolvePending（キャンセル→true／取消→false）・loadDraft', 'useField.changed'),
    ('pending', '(() =&gt; void)|null', 'null', 'guard・resolvePending', 'pendingNav → 移動確認ダイアログ'),
    ('confirmState', 'Confirm|null', 'null', 'confirm・closeConfirm', '汎用確認ダイアログ（1 つだけ）'),
    ('printing', 'boolean', 'false', 'setPrinting', '検査報告書オーバーレイ（draft を表示）'),
    ('toastState', '{msg,kind,id}', 'null', 'toast（id ＝ Date.now()）', 'Toast（新しいもので上書き）'),
    ('filter', 'ListFilter', "{from:'',to:'',q:'',status:''}", 'setFilter', 'filteredReports・SideNav の件数と前後移動'),
]
st = tbl(['名前', '型', '初期値', '書く操作', '使う場所'], [[C(a), b, c, d, e] for a, b, c, d, e in ST], 'st1')

# ② 派生値・効果
DV = [
    ('useMemo', 'adapter', '[settings]', 'createAdapter(settings, {token, onUnauthorized, user})。保存先が変わると作り直し → 認証の確認・refresh が連鎖'),
    ('useCallback', 'can(p)', '[user]', 'hasPermission(user, p)。user が無ければ常に false'),
    ('useCallback', 'refresh', '[adapter, toast, authorized]', '未ログインなら何もしない。患者・レポート・マスタを並列取得 → 選択値を取得（失敗しても初期値で続ける）'),
    ('useMemo', 'isDirty', '[draft, original, isNew]', '!!draft &amp;&amp; (isNew || JSON.stringify(draft) !== JSON.stringify(original))'),
    ('useCallback', 'guard(fn)', '[isDirty]', 'isDirty なら pending ＝ fn、違えば fn() をすぐ実行'),
    ('useMemo', 'optionMap・patientMap', '[optionCategories]・[patients]', 'code → カテゴリ、id → 患者 の Map'),
    ('useMemo', 'filteredReports', '[reports, filter, patientMap]', '期間・状態（unverified は照合なし）・語（患者 ID・氏名・カナ・Cine・PCI No・疾患・術者…）→ 施行日・Cine No の降順'),
    ('useMemo', 'form', '[draft, original, highlight, screen, isNew, can]', 'draft と original が両方あるときだけ FormApi を作る（無ければ null → 記録の画面は「選択してください」）'),
    ('useEffect', '認証の確認', '[adapter, settings.remoteUrl]', 'authChecked＝false・user＝null → Local：保存済みセッション → true ／ Remote：トークンがあれば GET /auth/me → true（alive で後着を捨てる）'),
    ('useEffect', '初回・再読込', '[refresh]', 'refresh が作り直される（ログイン・保存先変更）たびに自動で読込'),
    ('useEffect', '離脱の確認', '[isDirty]', 'beforeunload で isDirty ならブラウザの確認を出す'),
]
dv = tbl(['種類', '名前', '依存', '内容'], [[a, C(b), C(c), d] for a, b, c, d in DV], 'nw')

# ③ 公開 API
G = lambda t: tag('guard', '#ede7f6') if t else ''
API = [
    ('画面', 'goto(s)', '―', True, '同じ画面なら何もしない → setScreen'),
    ('画面', 'openReport(id, s?)', '―', True, 'getReport → getPatient（無ければ空の患者）→ loadDraft(false) → 一覧・集計からはカテ記録へ'),
    ('画面', 'newReport(患者|null)', 'edit（ボタン側）', True, 'createReport・主治医／紹介元を写す・履歴「新規作成」→ loadDraft(true)'),
    ('編集', 'form.set(path, v)', 'edit・confirm・verify', False, '③ の判定（詳細は 16-3）→ setAt で draft を作り直す'),
    ('編集', 'form.setMany(entries)', 'edit', False, '確定・権限なしは無視。値が !== のものだけ書く'),
    ('編集', 'save()', 'edit', False, '必須チェック → 患者（変更時）→ レポート → loadDraft → refresh（詳細は 16-2）'),
    ('編集', 'clearSection(sec)', '―', False, '確定済みは不可 → 確認 → SECTION_FACTORIES[sec]() で置換（未保存）'),
    ('編集', 'deleteReport(id)', 'deleteReport', False, '確認 → 削除。開いているレポートなら draft を<b>確認なしで</b>破棄して一覧へ'),
    ('データ', 'refresh()', 'ログイン中', False, '一覧・マスタ・選択値を読み直す（draft は触らない）'),
    ('データ', 'saveMasters(m)', 'masters', False, '保存 → masters を返却値で置換'),
    ('データ', 'saveOptionCategory(c)', 'masters', False, 'normalize → validate → 保存 → 一覧の該当だけ置換して mergeWithDefaults'),
    ('データ', 'resetSample()', 'seed', False, '確認 → 投入 → draft を<b>移動確認なしで</b>破棄して一覧へ → refresh'),
    ('設定', 'changeSettings(s)', '―', True, 'saveSettings → settings 更新 → draft を消して一覧へ（adapter 作り直し）'),
    ('認証', 'login(u, p)', '―', False, 'Local：ブラウザ内で照合・8 時間 ／ Remote：POST /auth/login → トークン保存'),
    ('認証', 'logout()', '―', True, 'サーバーへ通知 → セッション・トークン・user・draft・一覧を消して一覧へ'),
    ('表示', 'toast(msg, kind)', '―', False, '1 件だけ。後から来たもので上書き'),
    ('表示', 'confirm(c)／closeConfirm', '―', False, 'OK で closeConfirm → onOk（順に実行）'),
    ('表示', 'setPrinting(v)', '―', False, 'draft（<b>未保存の内容を含む</b>）を検査報告書で表示'),
    ('表示', 'resolvePending(discard)', '―', False, '取消：draft を戻して pending を実行 ／ キャンセル：黄色表示'),
    ('一覧', 'setFilter(f)', '―', False, '一覧の絞り込み（画面を移っても残る）'),
]
api = tbl(['分類', '関数', '権限', '移動確認', '動き'], [[a, C(b), c, G(d), e] for a, b, c, d, e in API], 'nw')

# ④ 権限表
R = ['admin 管理者', 'doctor 医師', 'secretary 秘書', 'viewer 閲覧']
PM = [
    ('read', [1, 1, 1, 1], '一覧・閲覧'),
    ('edit', [1, 1, 1, 0], '保存ボタン・新規作成・全入力（無いと form.readOnly）'),
    ('confirm', [1, 1, 0, 0], 'SideNav「入力中／確定」・form.set(report.status)'),
    ('verify', [1, 1, 0, 0], 'SideNav「未照合／照合済」・form.set(report.verified)'),
    ('deleteReport', [1, 1, 0, 0], '一覧の削除'),
    ('deletePatient', [1, 0, 0, 0], '患者の削除'),
    ('masters', [1, 0, 0, 0], 'マスタ・選択値ボタン'),
    ('seed', [1, 0, 0, 0], 'サンプル投入'),
    ('audit', [1, 0, 0, 0], '監査ログボタン'),
]
ok = '<b style="color:#2e7d32">○</b>'
pm = tbl(['権限'] + R + ['画面での使い道'], [[C(p)] + [ok if x else '－' for x in v] + [u] for p, v, u in PM], 'nw')

# 構成図（どの部品がどの状態を読むか）
DEP = dot_svg(f'''digraph G {{ {H} rankdir=LR; ranksep=0.5; nodesep=0.14;
 node [fontsize=10];
 subgraph cluster_a {{ label=<<B>AppContext（useApp）</B>>; fontsize=11; style="rounded,filled"; fillcolor="#f3f4fb"; color="#9fa8da";
  D [label="データ\\npatients・reports\\nmasters・options", fillcolor="#e8f5e9"];
  E [label="編集\\ndraft・original\\nisNew・highlight・form", fillcolor="#fff8e1"];
  N [label="画面\\nscreen・pending\\nfilter", fillcolor="#e3f2fd"];
  U [label="認証\\nuser・authRequired\\ncan", fillcolor="#eceff1"];
  V [label="表示\\nconfirm・toast\\nprinting", fillcolor="#fce4ec"];
 }}
 T [label="TopBar"]; S [label="SideNav"]; M [label="Main（App.tsx）"]; L [label="ReportList\\nStats"]; F [label="FormProvider\\n→ 各画面・入力部品"]; DL [label="ダイアログ類"];
 M -> N; M -> U; M -> V; M -> E;
 T -> E; T -> U; T -> N; T -> D;
 S -> E; S -> N; S -> U;
 L -> D; L -> N;
 F -> E [label="useForm"];
 DL -> D; DL -> U;
}}''')

col1 = box('① 状態（useState・useRef）全 21 件', st) + \
box('⑤ 再描画の範囲', '''<ul>
<li><b>Context は 1 つ</b>：api オブジェクトは毎描画で作り直す（useMemo なし）。useApp() を使う部品は、<b>どの状態が変わっても全部</b>描画し直す</li>
<li>入力 1 文字 → setDraft → AppProvider 再描画 → isDirty（JSON 全体の比較）→ form 作り直し → 全 useField が再計算</li>
<li>form の依存に <code>isNew</code>（中で未使用）が入り、<code>goto</code> は依存に無い（screen で代替）</li>
<li>Main の Ctrl／⌘＋S（app.save）は app が毎描画で変わるため、描画のたびに付け外し</li>
<li>OptionsProvider は optionMap（useMemo）なので、選択値が変わったときだけ下の値が変わる</li></ul>''')
PMB = box('④ 役割と権限（auth/permissions.ts・サーバーと同じ表）', pm +
    '<p class="muted">画面ではボタンの無効化と form.set の拒否に使う。最終の判断はサーバー（403）。Local 版はブラウザ内の判定だけ</p>')
col2 = box('② 派生値（useMemo・useCallback）と効果（useEffect）', dv) + box('③ 公開 API（AppApi）', api)
col3 = box('どの部品がどの状態を読むか', f'<div class="dg" style="height:84mm">{DEP}</div>') + PMB + \
    box('⑥ 状態を持たない部分', '''<ul>
<li><b>URL</b>：画面もレポート ID も URL に出さない（ルーターなし）。再読込すると一覧に戻る</li>
<li><b>サーバーのデータのキャッシュ</b>：専用の仕組みは無く、patients・reports を丸ごと持ち、保存・削除のたびに refresh で全件を取り直す</li>
<li><b>言語</b>：Context ではなく i18n モジュールの変数と listeners（useLang）。詳細は 16-4</li></ul>''')

body = f'<div class="wrap" style="grid-template-columns:146mm 150mm 1fr"><div class="col">{col1}</div><div class="col">{col2}</div><div class="col">{col3}</div></div>'
X = '''
.box p, .box li { font-size: 7.9pt !important; line-height: 1.36 !important; } table.t { font-size: 7.1pt; } table.t td, table.t th { padding: .25mm .9mm; line-height: 1.24; }
code { font-size: 6.9pt; } .st1 td:first-child code { word-break: break-all; } .st1 { table-layout: fixed; width: 100%; } .st1 td:nth-child(1){width:24%} .st1 td:nth-child(2){width:15%} .st1 td:nth-child(3){width:19%} .box h3 { font-size: 10.4pt; } .tag { font-size: 6.6pt; padding: 0 1mm; border-radius: 1mm; color: #4a148c; }
'''
html = page('FrontEnd 状態管理 詳細① AppContext', 'アプリ全体の状態 21 件・派生値と効果・公開 API・権限・再描画の範囲（state/AppContext.tsx 514 行を全件整理）',
            'DV-ST1', body, 'ソース：frontend/src/state/AppContext.tsx・screens.ts、auth/permissions.ts、App.tsx、components/layout/TopBar.tsx・SideNav.tsx。概要は 16、続きは 16-2〜16-4', CSS + X)
print(to_pdf('16-1_FrontEnd状態管理_AppContext詳細', html))
