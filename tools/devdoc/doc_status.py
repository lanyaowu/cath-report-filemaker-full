"""FrontEnd ステータス管理 詳細説明書（A4 縦・DEV-05）：仕組み・機能・グローバル状態・画面切替時の状態の引き継ぎ"""
import pathlib
import common
from common import build, cover, table, dot_svg, fig, lines

common.DATE = '2026-12-04'
PNG = pathlib.Path(__file__).parent / 'png_st'
C = lambda s: f'<code>{s}</code>'
H = 'graph [fontname="Noto Sans CJK JP", bgcolor="transparent"]; node [fontname="Noto Sans CJK JP", shape=box, style="rounded,filled", fillcolor="#ffffff", color="#90a4ae"]; edge [fontname="Noto Sans CJK JP", color="#78909c"];'


def img(name, cap, width='100%'):
    return f'<div class="fig"><img src="{(PNG / name).as_uri()}" style="width:{width};border:1px solid #cfd8dc;border-radius:1mm"></div><div class="cap">{cap}</div>'


B = []

# ---------------- 0
B.append('''<h1 class="nobreak" id="s0" style="break-before:page">0　この文書について</h1>
<h2 id="s0-1">目的と対象</h2>
<p>心カテーテルレポートシステムの FrontEnd（React・TypeScript）が、画面の「状態（ステータス）」をどこに持ち、どう変え、画面を切り替えたときに何を引き継ぐかを、ソースコードにもとづいて説明します。FrontEnd を保守・改修する開発者と、画面の動きを設計するアプリ設計者を対象にしています。</p>
<p>図を中心にした 1 枚の概要は「17 FrontEnd のステータス 概要（A3）」にあります。本書はその詳細版です。</p>
<h2 id="s0-2">この文書で扱う「ステータス」</h2>''' + table(['観点', '内容', '章'], [
    ['仕組み', '状態の置き場所（React の状態・ブラウザ保存・サーバー・画面の DOM）と、部品が状態を読み書きする経路', '1'],
    ['機能', 'ステータス管理が受け持つこと（認証・読込・編集・未保存の確認・保存・確定・入力欄の状態・画面切替・表示）', '2'],
    ['グローバル状態', 'アプリ全体で 1 つだけ持つ状態（AppContext の 21 件）と、その派生値・操作・寿命', '3'],
    ['画面切替時の引き継ぎ', '画面を移ったとき・別のレコードを開いたときに、残る状態・作り直す状態・消える状態', '4'],
], ['nw', '', 'c'], ['30mm', None, '10mm']) + '''
<h2 id="s0-3">用語</h2>''' + table(['用語', '意味'], [
    [C('AppContext'), 'アプリ全体の状態を持つ React Context（state/AppContext.tsx）。部品は <code>useApp()</code> で読む'],
    [C('draft'), '編集中のデータ（<code>{ patient, report }</code>）。全画面が同じ draft を読み書きする'],
    [C('original'), '開いた時点・保存した直後の draft の写し。変更の有無と黄色表示の比較に使う'],
    [C('isDirty'), '未保存の変更があるか。draft と original を JSON で比べる（新規は常に true）'],
    [C('highlight'), '変更した欄を黄色にするか。移動の確認で「キャンセル」を選ぶと true'],
    [C('guard(fn)'), '未保存の変更があれば移動の確認を出し、なければすぐ fn を実行する仕組み'],
    [C('pending'), '移動の確認中に保留している操作'],
    [C('screen'), '今の画面（12 種）。URL ではなく状態で切り替える'],
    [C('form'), 'フォーム層に渡す API（値・元の値・set・setMany・readOnly など）'],
    ['Scope・useField', '入力欄を draft のパス（例 <code>report.pci.lesions.0.mla</code>）と結ぶ仕組み'],
    [C('UNLOCKED'), '確定中でも変えられる項目（report.status・report.verified・登録者）'],
    ['StorageAdapter', 'データの読み書きの窓口。Local（ブラウザ内）と Remote（サーバー）の 2 種'],
], ['nw', ''], ['34mm', None]) + '''
<h2 id="s0-4">関連資料と版</h2><ul>
<li>A3：17 FrontEnd のステータス 概要、16 FrontEnd 状態管理（概要）、16-1〜16-4（AppContext・編集セッションと保存・フォーム層・認証と画面内の状態）</li>
<li>A4：ソースコード説明書（DEV-01）2 章 FrontEnd</li>
<li>本書はソース（2026-12-02 時点）とデモ版（demo/cath-report-demo.html）での確認（2026-12-04）にもとづきます。</li></ul>''')

# ---------------- 1 仕組み
def L(cls, title, items, sub=''):
    its = ''.join(f'<span class="it">{x}</span>' for x in items)
    return f'<div class="ly {cls}"><div class="lt">{title}<small>{sub}</small></div><div class="li">{its}</div></div>'
ARCH = '<div class="arch">' + \
    L('l-ui', '画面（部品）', ['TopBar', 'SideNav', 'Main：screen で画面を選ぶ', 'ダイアログ', '画面内の状態（タブ等・useState）'], '　表示と操作') + \
    '<div class="ar2"><span>▼ useApp・useForm・useField で<b>読む</b></span><span>▲ goto・save・form.set などで<b>変える</b></span></div>' + \
    L('l-form', 'フォーム層', ['FormProvider（app.form）', 'Scope（パスの基点）', 'useField（値・変更・参照・読取専用）', 'OptionsProvider（選択値）'], '　入力欄と draft をパスで結ぶ') + \
    '<div class="ar1">▲▼</div>' + \
    '<div class="ly l-ctx"><div class="lt">AppContext ＝ グローバル状態<small>　アプリに 1 つ・21 件</small></div><div class="li g5">' + \
    ''.join(f'<span class="it" style="background:{c}"><b>{t}</b><br>{d}</span>' for t, d, c in [
        ('認証', 'user・token・can', '#eceff1'), ('データ', '患者・レポート<br>マスタ・選択値', '#e8f5e9'),
        ('編集', 'draft・original<br>isNew・highlight', '#fff8e1'), ('画面', 'screen・pending<br>filter', '#e3f2fd'), ('表示', '確認・トースト<br>印刷', '#fce4ec')]) + \
    '</div></div>' + \
    '<div class="ar3"><span>▲▼ 読込・保存</span><span>▲▼ ログイン・設定</span><span>▲▼ 言語</span></div>' + \
    '<div class="g3">' + L('l-ad', 'StorageAdapter', ['Remote → サーバー（MongoDB）', 'Local → localStorage'], '') + \
    L('l-br', 'ブラウザに保存', ['sessionStorage：ログイン', 'localStorage：保存先・言語'], '') + \
    L('l-i18n', 'i18n モジュール', ['表示言語（Context 外）', 'DOM の文字を置き換え'], '') + '</div></div>'
B.append('<h1 id="s1">1　仕組み</h1><h2 id="s1-1">全体の構成</h2>'
         '<p>状態の中心は <b>AppContext</b>（React Context 1 つ）です。画面の部品はここから状態を読み、操作（goto・save・form.set など）で変えます。入力欄は <b>フォーム層</b>（FormProvider → Scope → useField）を通して draft の決まったパスを読み書きします。サーバーやブラウザへの保存は <b>StorageAdapter</b> だけが行います。</p>' +
         ARCH + '<div class="cap">図 1-1　状態の置き場所と読み書きの経路</div>' +
         '<h2 id="s1-2">状態の置き場所 4 種</h2>' + table(['置き場所', '例', '寿命', '変える人'], [
             ['React の状態（AppContext）', 'user・draft・original・screen・filter など 21 件', 'ページを開いている間（F5 で消える）', 'AppContext の操作だけ'],
             ['React の状態（画面内）', 'タブ・ダイアログの開閉・検索語など 42 か所', 'その画面を表示している間', 'その画面の部品'],
             ['ブラウザに保存', 'sessionStorage：ログイン ／ localStorage：保存先・言語・Local 版のデータ', 'タブを閉じるまで ／ 端末に残る', 'session.ts・storage・i18n'],
             ['サーバー', '患者・レポート・マスタ・選択値・監査ログ', 'ずっと（全端末で共有）', 'StorageAdapter 経由'],
             ['画面の DOM', 'main 領域のスクロール位置・入力中のカーソル', 'その要素がある間', 'ブラウザ（React は管理しない）'],
         ], ['nw', '', '', ''], ['36mm', None, '40mm', '34mm']) +
         '<h2 id="s1-3">部品の入れ子</h2><pre>main.tsx  i18n.start(保存した言語) → render(&lt;StrictMode&gt;&lt;App/&gt;)\n'
         'App\n└ AppProvider                 … AppContext（グローバル状態 21 件）\n'
         '   └ OptionsProvider          … 選択値マスタ（optionMap）\n'
         '      └ Main                  … ログイン画面 ／ アプリ本体を選ぶ。Ctrl+S\n'
         '         ├ TopBar・SideNav    … 画面の切替・保存・確定・照合・前後のレコード\n'
         '         ├ main\n'
         '         │  ├ ReportList ／ StatsScreen        … screen ＝ list ／ stats\n'
         '         │  └ FormProvider api={app.form}      … screen ＝ 記録の画面（10 種）\n'
         '         │     └ 各画面 → ScreenFrame（ロックの帯・患者属性ヘッダ）\n'
         '         │        └ Scope path="/report.pci" → 入力部品（useField）\n'
         '         └ 確認ダイアログ・移動の確認・印刷・トースト</pre>' +
         '<h2 id="s1-4">状態の読み方・変え方</h2>' + table(['フック・関数', '場所', '返すもの・使い方'], [
             [C('useApp()'), 'state/AppContext.tsx', 'AppApi（状態・派生値・操作）。TopBar・SideNav・一覧・ダイアログが使う'],
             [C('useForm()'), 'form/FormContext.tsx', 'FormApi（value・original・set・setMany・readOnly・highlight・screen・goto）'],
             [C('useField(path)'), 'form/FormContext.tsx', '1 項目の full・value・changed・ref・readOnly・refTitle。入力部品が使う'],
             [C('useVal(path)'), 'form/FormContext.tsx', '値だけを読む（計算・表示用）'],
             [C('useOptionList(code)'), 'form/OptionsContext.tsx', '選択値マスタの一覧（使用停止の扱いを含む）'],
             [C('useLang()'), 'i18n/index.tsx', '今の言語。setLang で切り替わると再描画'],
         ], ['nw', 'nw', ''], ['32mm', '40mm', None]))

FLOW = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.25; nodesep=0.35; node [fontsize=9.5]; edge [fontsize=8.5];
 S [label="サーバー\\n／localStorage", shape=cylinder, fillcolor="#e0f2f1"];
 R [label="refresh\\n一覧・マスタ・選択値"]; O [label="openReport\\nnewReport"]; L [label="loadDraft\\ndraft ＝ original", fillcolor="#fff8e1"];
 U [label="useField\\n入力欄に表示"]; W [label="form.set\\ndraft を作り直す", fillcolor="#fff3e0"]; D [label="isDirty\\n保存ボタン赤", fillcolor="#ffebee"];
 V [label="save\\n患者 → レポート", fillcolor="#e8eaf6"];
 S -> R [label="一覧"]; S -> O [label="1 件"]; O -> L -> U; U -> W [label="入力"]; W -> U; W -> D; D -> V; V -> S [label="PUT"]; V -> L [label="返却値", style=dashed]; V -> R [style=dashed];
}}''')
B.append('<h2 id="s1-5">データの流れ</h2>' + fig(FLOW, '図 1-2　読込 → 編集 → 保存の流れ（点線は保存後の読み直し）', '62%') + '''
<ul><li>一覧（patients・reports）は refresh で全件を取り、保存・削除のたびに全件を取り直します。専用のキャッシュはありません。</li>
<li>レコードを開くと、サーバーから 1 件を取り、<code>loadDraft</code> で draft と original に同じ内容を入れます。</li>
<li>入力すると <code>setAt</code> で draft を新しいオブジェクトに作り直します（元のオブジェクトは変えない）。</li>
<li>保存に成功すると、サーバーの返却値で draft と original を入れ直し、一覧も読み直します。</li></ul>
<h2 id="s1-6">再描画の仕組み</h2><ul>
<li>Context は 1 つで、公開する api オブジェクトは描画のたびに作り直します。そのため useApp() を使う部品は、<b>どの状態が変わっても</b>描画し直します。</li>
<li>入力 1 文字ごとに：setDraft → AppProvider 再描画 → isDirty（JSON 全体の比較）→ form 作り直し → すべての useField が再計算。</li>
<li>選択値（OptionsProvider）は optionMap を useMemo で持つので、選択値が変わったときだけ下の値が変わります。</li>
<li>表示言語は React の状態ではありません。i18n モジュールが DOM の文字を置き換え、useLang を使う部品だけが再描画します。</li></ul>
<h2 id="s1-7">設計の考え方と代償</h2>''' + table(['考え方', '利点', '代償'], [
    ['状態を Context 1 つに集める', '流れが追いやすい。どの画面からも同じ draft', '再描画の範囲が広い（項目数が多い画面で重くなりうる）'],
    ['draft と original の 2 つの写し', '変更の有無・取消・黄色表示が簡単', '比較が JSON 全体（キーの順序に依存）'],
    ['入力欄をパスで結ぶ', '画面を作るときに状態の受け渡しが要らない', 'パスの書き間違いは型で検出できない'],
    ['URL を使わず screen で切替', 'ルーターが要らない', '再読込・ブックマーク・ブラウザの戻るが使えない'],
    ['保存のたびに全件を取り直す', '一覧が常に最新', 'データが増えると遅くなる'],
], ['', '', ''], ['46mm', None, None]))

# ---------------- 2 機能
SESS = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.32; nodesep=0.45; node [fontsize=9.5]; edge [fontsize=8];
 N0 [label="未選択\\ndraft なし", fillcolor="#f5f5f5"]; N2 [label="新規（未保存）\\nisNew", fillcolor="#fffde7", color="#c9a400"];
 N1 [label="読込済\\n変更なし", fillcolor="#e3f2fd", color="#1565c0"]; N3 [label="編集中\\n保存ボタン赤", fillcolor="#ffebee", color="#c62828"];
 G [label="移動の確認", shape=diamond, fillcolor="#ede7f6", color="#6a1b9a"]; Y [label="黄色表示\\nhighlight", fillcolor="#fff59d", color="#c9a400"];
 N0 -> N1 [label="開く"]; N0 -> N2 [label="新規"]; N1 -> N3 [label="入力"]; N3 -> N1 [label="保存"]; N2 -> N1 [label="保存"];
 N3 -> G [label="移動"]; N2 -> G [style=dashed]; G -> N1 [label="取消"]; G -> Y [label="キャンセル"]; Y -> N1 [label="保存"]; G -> N0 [label="取消（新規）", style=dashed];
 N3 -> N0 [label="開いているレコードの削除\\nサンプル投入（確認なし）", color="#c62828", fontcolor="#c62828", style=dashed];
}}''')
B.append('<h1 id="s2">2　機能</h1><h2 id="s2-1">機能の一覧</h2>' + table(['機能', '内容', '主な状態', '主な関数'], [
    ['認証・権限', 'ログイン・ログイン切れ・ログアウト。役割ごとの権限でボタンと入力を制御', 'user・tokenRef・authChecked', 'login・logout・can'],
    ['データの読込', '一覧・マスタ・選択値を読む。保存先（Local／Remote）を切り替える', 'patients・reports・masters・optionCategories・settings', 'refresh・changeSettings'],
    ['編集セッション', 'レコードを開く・新規作成し、全画面で同じ draft を編集', 'draft・original・isNew', 'openReport・newReport・form.set'],
    ['未保存と移動の確認', '変更の有無を判定し、画面を移るときに確認する', 'isDirty・pending・highlight', 'guard・resolvePending'],
    ['保存', '必須を確かめ、患者 → レポートの順に保存して読み直す', 'draft・original', 'save'],
    ['確定・照合', 'レポートの状態を変え、確定中は読み取り専用にする', 'report.status・report.verified', 'form.set・readOnly'],
    ['入力欄の状態', '変更・参照のみ・読み取り専用・必須・異常値の見た目', 'draft・original・highlight・screen', 'useField'],
    ['画面の切替', '画面を移る・前後のレコードへ移る。画面内の状態は作り直す', 'screen・filter', 'goto・openReport'],
    ['表示・言語', '確認ダイアログ・トースト・検査報告書・表示言語', 'confirmState・toastState・printing・lang', 'confirm・toast・setPrinting・setLang'],
], ['nw', '', '', ''], ['26mm', None, '44mm', '34mm']))

B.append('''<h2 id="s2-2">認証・権限</h2>
<p>ログインの状態は <code>user</code>（画面で使う利用者）と <code>tokenRef</code>（Remote のトークン）で持ち、sessionStorage にも保存します。起動時と保存先を変えたときに「認証の確認」を行い、保存済みのログインがあれば戻します（Remote は <code>GET /auth/me</code> で確かめる）。</p>''' + table(['きっかけ', '状態の変化', '画面'], [
    ['ログイン成功', 'token・user を sessionStorage へ（Local は 8 時間）→ refresh', '一覧'],
    ['ログイン切れ（どの通信でも 401）', 'セッション・token・user を消す。<b>draft・screen は残す</b>', 'ログイン画面 → ログインで元の画面へ'],
    ['ログアウト（移動確認つき）', 'サーバーへ通知 → セッション・draft・一覧を消す（マスタ・選択値は残す）', '一覧（ログイン画面）'],
    ['保存先の変更', 'adapter を作り直し、認証の確認からやり直す', 'ログイン画面'],
], ['nw', '', ''], ['44mm', None, '42mm']) + '<p>権限は <code>can(権限)</code> で判定します（auth/permissions.ts。サーバーと同じ表）。</p>' + table(['権限', '管理者', '医師', '秘書', '閲覧', '画面での使い道'], [
    ['read', '○', '○', '○', '○', '一覧・閲覧'], ['edit', '○', '○', '○', '－', '保存・新規作成・入力（無いと読み取り専用）'],
    ['confirm', '○', '○', '－', '－', '入力中 ⇄ 確定'], ['verify', '○', '○', '－', '－', '未照合 ⇄ 照合済'],
    ['deleteReport', '○', '○', '－', '－', 'レポートの削除'], ['masters・seed・audit・deletePatient', '○', '－', '－', '－', 'マスタ・選択値・サンプル投入・監査ログ・患者の削除'],
], ['nw', 'c', 'c', 'c', 'c', ''], ['46mm', '12mm', '12mm', '12mm', '12mm', None]))

B.append('''<h2 id="s2-3">データの読込</h2><ul>
<li><code>refresh()</code>：ログイン中だけ動きます。患者・レポート・マスタを並列に取り、続けて選択値マスタを取ります。選択値の取得に失敗しても初期値で続け、サーバーが未対応（404）なら <code>optionMastersSupported ＝ false</code> にして保存できないことを示します。</li>
<li>refresh はログイン・保存先の変更のたびに自動で呼ばれます（useEffect）。保存・削除・マスタ保存・サンプル投入のあとにも呼びます。</li>
<li><b>refresh は draft を変えません</b>。編集中の内容は読み直しで消えません。</li>
<li>一覧の絞り込み（filter）は AppContext に持つので、画面を移っても残ります。</li></ul>
<h2 id="s2-4">編集セッション</h2>''' + fig(SESS, '図 2-1　編集セッションの状態', '78%') + '''<ul>
<li>状態は専用の変数ではなく、draft・original・isNew・highlight・pending の組み合わせで決まります。</li>
<li><code>loadDraft(d, isNew)</code> は draft と original に同じ内容を入れ、highlight を消します。開く・新規作成・保存成功のときに呼ばれます。</li>
<li>新規作成は isNew ＝ true で、保存するまで常に「変更あり」です。主治医・紹介元は患者から写します。</li>
<li>「保存中」の状態はありません。</li></ul>''')

B.append('<h2 id="s2-5">未保存の検知と移動の確認</h2><p><code>isDirty</code> が true の間、保存ボタンが赤い「保存 ●」になり、ブラウザを閉じる・再読込するときはブラウザの確認が出ます。画面を移る操作は <code>guard</code> を通り、確認が出ます。</p>' +
         img('c_dirty.png', '図 2-2　未保存の変更があるときの保存ボタン', '80%') + img('c_guard.png', '図 2-3　移動の確認（取消／キャンセル）', '62%') +
         table(['選んだボタン', '状態の変化', '結果'], [
             ['取消', '既存：draft ← original ／ 新規：draft・original を消す。highlight ＝ false。保留した操作を実行', '変更を捨てて移る'],
             ['キャンセル', 'highlight ＝ true。保留した操作は捨てる', '移らない。original と違う欄が黄色'],
         ], ['nw', '', ''], ['24mm', None, '44mm']) + img('c_changed.png', '図 2-4　キャンセルの後：変更した欄が黄色', '62%') +
         '<div class="note">移動の確認の対象：画面の切替（同じレポートの別画面も含む）・別のレコードを開く・前後のレコード・新規作成・ログアウト・保存先の変更。対象でないもの：保存・一覧の絞り込み・確定／照合・印刷。</div>')

B.append('<h2 id="s2-6">保存</h2>' + table(['#', '処理', '失敗したとき'], [
    ['1', 'draft・original が無ければ何もしない。edit 権限が無ければトースト', '―'],
    ['2', '患者 ID・氏名・施行日が空なら「必須項目が未入力です」', '保存しない'],
    ['3', '患者が変わったか（新規は必ず）を original と比べる', '―'],
    ['4', 'report に患者の参照・更新日時、history に「保存（画面名）」と利用者名を加える', '―'],
    ['5', '患者が変わっていれば savePatient（PUT /patients/:id）', 'トースト。draft は残る'],
    ['6', 'saveReport（PUT /reports/:id）。サーバーは確定済みの内容変更・版の不一致を 409 で拒否', 'トースト。<b>患者だけ保存済み</b>になりうる'],
    ['7', '返却値で loadDraft（original を更新・黄色を消す）→ refresh → 「保存しました」', '―'],
], ['c', '', ''], ['8mm', None, '48mm']) + '<p>ログイン切れ（401）のときは「ログインの有効期限が切れました…（入力内容は残っています）」と表示し、ログイン後にもう一度保存できます。</p>')

B.append('<h2 id="s2-7">確定・照合</h2><p>SideNav の「入力中／確定」「未照合／照合済」のボタンは、<code>form.set</code> で <b>draft だけ</b>を変えます。保存して初めてサーバーに残り、移動の確認で「取消」を選ぶと元に戻ります。確定にするときは、未入力・食い違いの確認（confirmWarnings・confirmMismatches）を出します。</p>' +
         table(['操作', '確定中', '照合済'], [
             ['入力欄・ラジオ・チェック', '読み取り専用（「確定済みのため編集できません」）', '影響なし'],
             ['自動計算・前回コピー（setMany）', '無視', '影響なし'],
             ['繰り返しの追加・削除・セクションのクリア', '押せない／「確定済みのレポートはクリアできません」', '影響なし'],
             ['登録者・状態・照合（UNLOCKED）', '変えられる', 'verify 権限で切替'],
             ['サーバー', '内容の変更を 409 で拒否・確定済みは削除不可', '―'],
         ], ['nw', '', ''], ['52mm', None, '30mm']))

SET = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.18; nodesep=0.4; node [fontsize=9.5]; edge [fontsize=8.5];
 A [label="form.set(path, v)", fillcolor="#e8eaf6"]; E [label="edit 権限？", shape=diamond]; P1 [label="status かつ\\nconfirm なし？", shape=diamond];
 P2 [label="verified かつ\\nverify なし？", shape=diamond]; L [label="確定中かつ\\nUNLOCKED 以外？", shape=diamond]; W [label="draft を作り直す", fillcolor="#e8f5e9"];
 X [label="無視（表示なし）", fillcolor="#eceff1"]; T [label="トースト（権限なし）", fillcolor="#ffebee"];
 {{rank=same; P1; T;}} A -> E; E -> X [label="なし"]; E -> P1 [label="あり"]; P1 -> T [label="はい"]; P1 -> P2 [label="いいえ"]; P2 -> T [label="はい"]; P2 -> L [label="いいえ"]; L -> X [label="はい"]; L -> W [label="いいえ"];
}}''')
B.append('<h2 id="s2-8">入力欄の状態</h2>' + table(['結果（useField）', '決め方', '見た目'], [
    [C('value'), 'draft のパスの値', '―'],
    [C('changed'), 'highlight かつ original と違う（オブジェクトは JSON、ほかは空と null を同じとみなす）', '黄色（.changed）'],
    [C('ref'), 'その項目の主画面（OWNERSHIP）に今の画面が入っていない', '薄い青・点線＋「〇〇で編集 →」'],
    [C('readOnly'), '確定中・edit 権限なし・ref のどれか', '入力不可'],
    ['（部品側）', '必須で空 ／ 検査値の基準範囲外', 'ピンク（.req）／ ピンク（.abn）'],
], ['nw', '', ''], ['26mm', None, '50mm']) + fig(SET, '図 2-5　値を書くとき（form.set）の判定。setMany は確定中・権限なしで全部を無視', '64%') +
         '''<h2 id="s2-9">表示・言語</h2><ul>
<li><b>確認ダイアログ</b>（confirmState）：1 つだけ。OK で閉じてから処理を実行します。</li>
<li><b>トースト</b>（toastState）：1 件だけで、新しいもので上書き。成功は 2.2 秒、エラーは 5 秒で消えます。画面を移っても表示は続きます。</li>
<li><b>検査報告書</b>（printing）：draft をそのまま表示します。<b>保存前の内容</b>も出ます。</li>
<li><b>表示言語</b>：localStorage の cath.lang に保存し、i18n モジュールが画面の文字を置き換えます。React の状態（draft など）は日本語のままです。</li></ul>''')

# ---------------- 3 グローバル状態
B.append('<h1 id="s3">3　グローバル状態</h1><h2 id="s3-1">状態の一覧（AppContext 21 件）</h2>' + table(['グループ', '名前', '型・初期値', '変える操作'], [
    ['設定', C('settings'), '保存先の設定（localStorage ＋ 固定設定）', 'changeSettings'],
    ['認証', C('tokenRef'), 'ref・null', 'login・認証の確認・401・logout'],
    ['認証', C('user'), '利用者・null', '同上'],
    ['認証', C('authChecked'), 'false', '認証の確認'],
    ['認証', C('onUnauthorized'), 'ref（401 のときに呼ぶ処理）', '描画のたびに設定'],
    ['データ', C('patients'), '患者の配列・[]', 'refresh・logout'],
    ['データ', C('reports'), 'レポートの配列・[]', 'refresh・logout'],
    ['データ', C('masters'), 'マスタ・既定値', 'refresh・saveMasters'],
    ['データ', C('optionCategories'), '選択値マスタ・既定値', 'refresh・saveOptionCategory'],
    ['データ', C('optionMastersSupported'), 'true', 'refresh'],
    ['データ', C('loading'), 'false', 'refresh の前後'],
    ['画面', C('screen'), "'list'", 'goto・openReport・newReport・削除・logout'],
    ['編集', C('original'), 'null', 'loadDraft・取消・削除・切替'],
    ['編集', C('draft'), 'null', 'loadDraft・form.set／setMany・取消・clearSection'],
    ['編集', C('isNew'), 'false', 'loadDraft・取消'],
    ['編集', C('highlight'), 'false', 'resolvePending・loadDraft'],
    ['画面', C('pending'), 'null', 'guard・resolvePending'],
    ['表示', C('confirmState'), 'null', 'confirm・closeConfirm'],
    ['表示', C('printing'), 'false', 'setPrinting'],
    ['表示', C('toastState'), 'null', 'toast'],
    ['画面', C('filter'), '期間・語・状態（空）', 'setFilter'],
], ['nw', 'nw', '', ''], ['18mm', '46mm', None, '62mm']))

B.append('<h2 id="s3-2">派生値</h2>' + table(['名前', '計算', '使う場所'], [
    [C('adapter'), '保存先の設定から Local／Remote のアダプターを作る', '全通信'],
    [C('authorized'), 'user がある', 'refresh を動かすか'],
    [C('authRequired'), '認証の確認が済み、user が無い', 'ログイン画面を出すか'],
    [C('can(p)'), '利用者の役割と権限表', 'ボタン・入力の可否'],
    [C('isDirty'), 'draft あり かつ（新規 または draft と original が違う）', '保存ボタン・移動の確認・ブラウザの確認'],
    [C('pendingNav'), 'pending がある', '移動の確認ダイアログ'],
    [C('filteredReports'), 'filter で絞り、施行日・Cine No の降順', '一覧・SideNav の件数と前後のレコード'],
    [C('form'), 'draft と original があれば FormApi を作る', 'FormProvider'],
    [C('optionMap・patientMap'), 'コード → 選択値、ID → 患者', '選択値・一覧'],
], ['nw', '', ''], ['36mm', None, '52mm']))

B.append('<h2 id="s3-3">公開する操作</h2>' + table(['分類', '操作', '移動の確認', '動き'], [
    ['画面', C('goto(s)'), '○', '同じ画面なら何もしない。違えば screen を変える'],
    ['画面', C('openReport(id, s?)'), '○', '1 件を読み draft に入れる。一覧・集計からはカテ記録へ、それ以外は今の画面のまま'],
    ['画面', C('newReport(患者)'), '○', '空のレポートを作る。患者ありはカテ記録、なしは患者情報入力へ'],
    ['編集', C('form.set／setMany'), '―', '権限と確定を確かめて draft を作り直す'],
    ['編集', C('save()'), '―', '2.6 の流れ'],
    ['編集', C('clearSection(sec)'), '―', '確認してセクションを既定値に戻す（保存まで反映しない）'],
    ['編集', C('deleteReport(id)'), '―', '確認して削除。開いているレコードなら draft を消して一覧へ'],
    ['データ', C('refresh()・saveMasters・saveOptionCategory・resetSample'), '―', '読み直し・マスタ保存・サンプル投入（draft を消す）'],
    ['設定', C('changeSettings(s)'), '○', '保存先を変え、draft を消して一覧へ'],
    ['認証', C('login・logout'), 'logout ○', 'ログイン・ログアウト'],
    ['表示', C('toast・confirm・setPrinting・setFilter・resolvePending'), '―', '表示の操作'],
], ['nw', '', 'c', ''], ['14mm', '62mm', '16mm', None]))

B.append('<h2 id="s3-4">ブラウザに保存する状態</h2>' + table(['キー', '場所', '中身', '消えるとき'], [
    [C('cath.auth:&lt;URL&gt;'), 'session', 'Remote のログイン（token・期限・利用者）', '401・ログアウト・期限切れ・タブを閉じる'],
    [C('cath.auth:local'), 'session', 'Local のログイン（8 時間）', 'ログアウト・期限切れ・タブを閉じる'],
    [C('cath.storageSettings'), 'local', '保存先（Local／Remote・URL）', '残る（固定設定があれば固定が優先）'],
    [C('cath.lang'), 'local', '表示言語', '残る'],
    [C('cath.patients・reports・masters'), 'local', 'Local 版のデータ', '残る（容量超過で保存エラー）'],
    [C('cath.optionMasters・cath.audit・cath.seeded'), 'local', 'Local 版の選択値・監査ログ（2,000 件）・サンプルの版', '残る'],
], ['nw', 'c', '', ''], ['52mm', '12mm', None, '48mm']))

EV = ['画面を移る*', '前後のレコード*', '保存成功', '確認で取消', '確認でキャンセル', 'ログアウト', 'ログイン切れ', '保存先の変更', 'F5', 'タブを閉じる']
KM = {'o': ('残る', '#c8e6c9'), 'n': ('新しく', '#bbdefb'), 'x': ('消える', '#ffcdd2'), 'b': ('戻る', '#ffe0b2'), 'y': ('点く', '#fff59d'), '-': ('―', '#f5f5f5')}
ROWS = [('ログイン', 'oooooxxnox'), ('一覧', 'oonooxonnx'), ('マスタ・選択値', 'oonoooonnx'), ('draft', 'onnboxoxxx'), ('未保存の変更', '--xxoxoxxx'),
        ('黄色表示', 'oxxxyxoxxx'), ('screen', 'noonononnx'), ('filter', 'ooooooooxx'), ('画面内のタブ等', 'xooxoxxxxx'), ('スクロール位置', 'oooooxxxxx'),
        ('保存先・言語', 'ooooooonoo'), ('Local 版のデータ', 'oonoooonoo')]
hm = '<table class="hm"><tr><th>状態</th>' + ''.join(f'<th>{e}</th>' for e in EV) + '</tr>' + ''.join(
    f'<tr><td class="nw"><b>{n}</b></td>' + ''.join(f'<td class="c" style="background:{KM[c][1]}">{KM[c][0]}</td>' for c in v) + '</tr>' for n, v in ROWS) + '</table>'
B.append('<h2 id="s3-5" style="break-before:page">状態の寿命</h2><p>操作・出来事ごとに、各状態が残るか、新しくなるか、消えるかをまとめます（* は未保存の変更がない場合）。</p>' + hm +
         '<p style="font-size:8.3pt">「保存先の変更」でのログインの「新しく」は、新しい保存先でログインを確かめ直す意味です。「ログイン切れ」ではログイン画面に替わるため、画面の部品とスクロール位置は作り直されますが、draft・screen は残ります。</p>'
         '<h2 id="s3-6">グローバルに置かない状態</h2><ul>'
         '<li><b>画面内の状態</b>：タブ・ダイアログの開閉・検索語は各画面の useState（42 か所）。4.4 を参照。</li>'
         '<li><b>URL</b>：画面もレコードも URL に出しません。再読込すると一覧に戻ります。</li>'
         '<li><b>スクロール位置</b>：main 要素のスクロールはブラウザが持ち、React は管理しません。</li>'
         '<li><b>表示言語</b>：i18n モジュールの変数と listeners（Context ではない）。</li></ul>')

# ---------------- 4 画面切替
GUARD = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.25; nodesep=0.35; node [fontsize=9.5]; edge [fontsize=8.5];
 S [label="SideNav・TopBar で画面を選ぶ → goto(画面)", fillcolor="#e3f2fd", color="#1565c0"];
 Q0 [label="同じ画面？", shape=diamond]; X [label="何もしない", fillcolor="#eceff1"];
 Q1 [label="未保存の変更？", shape=diamond]; MD [label="移動の確認（pending ＝ 移動）", fillcolor="#ede7f6", color="#6a1b9a"];
 DS [label="取消：draft ← original（新規は破棄）\\nhighlight ＝ false", fillcolor="#ffe0b2"]; CX [label="キャンセル：移動しない\\nhighlight ＝ true", fillcolor="#fff59d"];
 SC [label="setScreen(画面)", fillcolor="#e8eaf6", color="#3949ab"];
 R [label="Main が描画：一覧／集計 ／ レコードなし→案内 ／ FormProvider ＋ 画面", fillcolor="#f5f5f5"];
 K [label="前の画面の部品は破棄・新しい画面は初期値で作る\\nAppContext はそのまま・main のスクロール位置は残る", fillcolor="#e8f5e9", color="#2e7d32"];
 S -> Q0; Q0 -> X [label="はい"]; Q0 -> Q1 [label="いいえ"]; Q1 -> SC [label="なし"]; Q1 -> MD [label="あり"]; MD -> DS [label="取消"]; MD -> CX [label="キャンセル"]; DS -> SC; SC -> R -> K;
}}''')
B.append('<h1 id="s4">4　画面切替時の状態の引き継ぎ</h1><h2 id="s4-1">画面の種類と切替の入口</h2>' + table(['画面', 'レコードが必要', 'セクション'], [
    ['一覧・集計', '不要', '―'], ['患者情報入力', '必要', 'patient'], ['カテ記録・CAG/LVG・Restudy・PCI・Pressure/IVUS・画像・PCPS・カンファレンス・MACE', '必要', '各セクション']], ['', 'c', ''], [None, '24mm', '26mm']) +
    '<p>レコードが必要な画面は、draft が無いと SideNav で押せません（デモで 10 画面が無効になることを確認）。切替の入口は次のとおりです。</p>' + table(['入口', '呼ぶ操作', '移動の確認'], [
        ['SideNav の画面名', 'goto(画面)', '○'], ['TopBar の「一覧」「全レコード」「検索」', 'goto(list)（全レコードは先に絞り込みを消す）', '○'],
        ['一覧の「開く」・集計の行', 'openReport(id)', '○'], ['SideNav の |◀ ◀ ▶ ▶|', 'openReport(id)（今の画面のまま）', '○'],
        ['TopBar の「新規作成」', 'newReport(患者)', '○'], ['参照欄の「〇〇で編集 →」', 'form.goto(画面)', '○'],
        ['ログアウト・保存先の変更', 'logout・changeSettings', '○'], ['削除・サンプル投入', 'deleteReport・resetSample', '×（確認ダイアログのみ）'],
    ], ['', '', 'c'], ['54mm', None, '30mm']))
B.append('<h2 id="s4-2">切替の手順</h2>' + fig(GUARD, '図 4-1　画面を切り替えるときの手順'))
B.append('<h2 id="s4-3">引き継ぐもの・作り直すもの・残るもの</h2>' + table(['区分', '状態', '理由'], [
    ['<span class="tag t-ok">引き継ぐ</span>', 'draft・original・isNew・highlight（AppContext の全部）', 'AppProvider は画面の外にあり、画面を移っても作り直されない'],
    ['<span class="tag t-ok">引き継ぐ</span>', '一覧・マスタ・選択値・絞り込み（filter）・ログイン・設定', '同上'],
    ['<span class="tag t-ok">引き継ぐ</span>', '患者属性ヘッダ・SideNav の状態と登録履歴', 'draft から毎回描画する'],
    ['<span class="tag t-ng">作り直す</span>', '画面内のタブ・サブタブ・ダイアログの開閉・画像の選択', '画面の部品が別の部品に替わり、前の部品の useState は破棄される'],
    ['<span class="tag t-gr">残る</span>', 'main のスクロール位置', '同じ main 要素の中身だけが替わる。先頭に戻す処理が無い（新しい画面が短ければ下端）'],
    ['<span class="tag t-ng">移れない</span>', '未保存の変更', '移動の確認で「取消」なら捨てて移る、「キャンセル」なら移らない。変更を持ったまま別の画面へは移れない'],
], ['nw', '', ''], ['20mm', '66mm', None]) +
    '<div class="note"><b>同じ画面のままレコードを移る場合は部品を残します。</b>記録の画面で前後のレコードへ移ると openReport は画面を変えません。同じ種類の部品が同じ位置に描画されるため React は作り直さず、タブなどの選択はそのまま残ります（デモで PCI の Device タブが残ることを確認）。</div>')

B.append('<h2 id="s4-4">画面ごとの初期状態</h2><p>画面を移ると、次の状態は初期値に戻ります。</p>' + table(['画面・部品', '状態', '初期値'], [
    ['カテ記録 検査値', 'tab・sub（入院時・生化学など）', "'adm'・'chem'"], ['カテ記録 前回からコピー', 'dlg', '閉じる'],
    ['CAG/LVG', 'tab', "'cag'"], ['PCI', 'tab・master（デバイスマスタ）', "'basic'・閉じる"],
    ['PCI 参考資料・検索用・AMI', 'tab・idx・sheet', "'type'・'0'・閉じる"], ['Pressure/IVUS', 'tabSel', "'pw'"],
    ['カンファレンス・MACE', 'tab・tabSel', "'basic'・'0'"], ['PCPS', 'sheet', '閉じる'], ['画像', 'sel・cat・viewer', '0・全部・閉じる'],
    ['TopBar・SideNav', 'dlg・showHist', '閉じる（画面の外なので画面切替では消えない）'],
], ['', '', ''], ['46mm', '58mm', None]))

B.append('<h2 id="s4-5">レコードを開くときに移る画面</h2>' + table(['操作', '移る画面', '画面の部品'], [
    ['一覧・集計から開く', 'カテ記録', '作り直す'],
    ['記録の画面で前後のレコード', '今の画面のまま', '残す（タブもそのまま）'],
    ['新規作成：患者を選ぶ ／ 選ばない', 'カテ記録 ／ 患者情報入力', '作り直す'],
    ['一覧・集計へ（変更なし）', '一覧・集計', 'draft は残る。記録の画面へ戻ると同じレコード'],
    ['ログアウト・保存先の変更・開いているレコードの削除・サンプル投入', '一覧', 'draft を消す'],
], ['', 'nw', ''], ['70mm', '36mm', None]) +
    '<p>一覧へ移っても draft は残るため、SideNav の記録の画面は押せるままです（デモで無効の画面が 0 になることを確認）。</p>')

B.append('''<h2 id="s4-6">未保存の変更と画面切替</h2><ul>
<li>全画面が同じ draft を使うので、仕組みとしては変更を持ったまま別の画面で続けられます。しかし <code>goto</code> も guard を通るため、<b>変更があると同じレポートの別画面へ移るときも確認が出ます</b>。続けるには先に保存します。</li>
<li>「取消」は全画面の変更をまとめて捨てます（その画面の変更だけではありません）。</li>
<li>「キャンセル」の後は highlight が true のまま残ります。保存・取消・別のレコードを開くまで黄色表示が続きます。</li>
<li>新規作成中（未保存）に「取消」を選ぶと、レポートごと破棄され、移った先は「一覧から選択してください」の表示になります。</li></ul>
<h2 id="s4-7">ログイン切れ・ログアウト・保存先の変更</h2>''' + table(['出来事', 'draft', '画面', '画面の部品'], [
    ['ログイン切れ（401）', '残る', '残る（ログイン後に同じ画面）', 'ログイン画面に替わるため全部作り直す（タブは初期値）'],
    ['ログアウト', '移動の確認の後に消す', '一覧', '作り直す'],
    ['保存先の変更', '移動の確認の後に消す', '一覧', '作り直す（ログインからやり直し）'],
    ['F5（再読込）', 'ブラウザの確認の後に消える', '一覧', 'すべて初期値（ログインは sessionStorage から戻る）'],
], ['nw', '', '', ''], ['28mm', '32mm', '40mm', None]))

STEPS = ['一覧', '開く', '入力', 'PCI へ', 'キャンセル', '保存', 'PCI へ', 'Device タブ', '次のレコード', 'CAG へ', 'PCI へ']
TL = [('screen', ['一覧', 'カテ記録', 'カテ記録', '（確認）', 'カテ記録', 'カテ記録', 'PCI', 'PCI', 'PCI', 'CAG/LVG', 'PCI']),
      ('draft', ['なし', 'A', 'A＋変更', 'A＋変更', 'A＋変更', 'A 保存済', 'A', 'A', 'B', 'B', 'B']),
      ('isDirty', ['―', 'false', 'true', 'true', 'true', 'false', 'false', 'false', 'false', 'false', 'false']),
      ('highlight', ['false', 'false', 'false', 'false', 'true', 'false', 'false', 'false', 'false', 'false', 'false']),
      ('PCI タブ', ['―', '―', '―', '―', '―', '―', '基本', 'Device', 'Device', '―', '基本'])]
tl = '<table class="tl"><tr><th></th>' + ''.join(f'<th class="c">{i + 1}<br>{s}</th>' for i, s in enumerate(STEPS)) + '</tr>' + ''.join(
    f'<tr><td class="nw"><b>{r}</b></td>' + ''.join(f'<td class="c">{v}</td>' for v in vs) + '</tr>' for r, vs in TL) + '</table>'
B.append('<h2 id="s4-8">操作例での状態の推移</h2>' + tl + '<ul style="font-size:8.6pt"><li>3→4：変更があるので PCI へ移ろうとすると確認。5：キャンセルで黄色表示。6：保存で黄色が消え、変更なしに。</li>'
         '<li>8→9：PCI のまま次のレコードへ移るとタブ（Device）は残る。10→11：別の画面を経由するとタブは「基本」に戻る。</li></ul>')

B.append('<h2 id="s4-9">デモでの確認結果</h2><p>デモ版（Local 版・医師でログイン・1600×900）で次を確かめました（2026-12-04）。</p>' + img('pci_tabs.png', '図 4-2　PCI の Device タブ（SideNav の |◀ ◀ ▶ ▶| で前後のレコードへ移ってもタブは残る）', '96%') + table(['確認したこと', '結果'], [
    ['レコード未選択のとき、記録の画面のボタン', '10 画面が無効'],
    ['一覧から開いたときの画面', 'カテ記録（検査値のタブは「入院時」）'],
    ['PCI で Device タブ → CAG/LVG → PCI', 'タブは「基本」に戻る'],
    ['PCI で Device タブ → 次のレコード', 'PCI のまま、タブは Device のまま'],
    ['カテ記録で下へスクロール → 別の画面', 'スクロール位置は残る（例 300 → 50。新しい画面の下端に合わせる）'],
    ['一覧で「大動」と絞り込み → 集計 → 一覧', '絞り込みは残る'],
    ['変更なしで一覧へ → カテ記録', '同じレコード（draft は残る）。記録の画面の無効は 0'],
    ['入力して別の画面へ', '移動の確認が出る。保存ボタンは btn-dirty（赤）'],
    ['確認で「キャンセル」', '移らず、変更した欄 1 つが黄色'],
    ['確認で「取消」', '移った先へ。カテ記録に戻ると値は元の値（169）'],
], ['', ''], ['76mm', None]))

# ---------------- 5
B.append('<h1 id="s5">5　注意と課題・改善案</h1><h2 id="s5-1">注意</h2><ul>'
         '<li><b>画面を移るたびに保存が要る</b>：変更があると同じレポートの別画面へ移るときも確認が出る。「取消」は全画面の変更を捨てる。</li>'
         '<li><b>タブは画面を移ると戻る</b>：作業していたタブ（PCI の Device など）は、別の画面を経由すると初期値に戻る。</li>'
         '<li><b>スクロール位置は戻らない</b>：新しい画面が前の画面のスクロール位置から表示される。</li>'
         '<li><b>保存中の状態が無い</b>：保存ボタンは押せたままで、連打・Ctrl+S の繰り返しで保存が重なる。</li>'
         '<li><b>確認なしで消える</b>：開いているレコードの削除・サンプル投入は、未保存の変更があっても移動の確認を出さない。</li>'
         '<li><b>別の利用者で再ログイン</b>：ログイン切れの後に別の利用者でログインしても draft は残り、その利用者の名前で保存できる。</li>'
         '<li><b>患者だけ保存済み</b>：レポートの保存だけ失敗すると、次の保存で患者をもう一度送る。</li>'
         '<li><b>「全レコード」</b>：絞り込みを先に消すため、移動を「キャンセル」しても絞り込みは消えたまま。</li>'
         '<li><b>検査報告書は保存前の内容</b>：draft をそのまま印刷する。</li>'
         '<li><b>再読込で一覧に戻る</b>：画面・レコードは URL に無いため、F5 で開いていたレコードと画面が消える。</li></ul>' +
         '<h2 id="s5-2">改善案</h2>' + table(['#', '改善案', '内容', '効果', '規模'], [
             ['1', '「保存して移動」ボタン', '移動の確認に「保存して移動」を加える（保存成功後に保留した操作を実行）', '画面を移るたびの手間が減る', 'S'],
             ['2', '保存中の状態', 'saving を AppContext に持ち、保存ボタンと Ctrl+S を止める', '二重送信を防ぐ', 'S'],
             ['3', '削除・サンプル投入も guard', 'deleteReport（開いているレコード）・resetSample を guard で包む', '未保存の変更を守る', 'S'],
             ['4', '画面ごとのタブを残す', '画面ごとのタブを AppContext（または sessionStorage）に持つ', '戻ったときに同じタブから続けられる', 'M'],
             ['5', 'スクロールを先頭へ', 'screen が変わったら main.scrollTop ＝ 0（画面ごとに位置を覚える案も）', '画面の先頭から表示', 'S'],
             ['6', 'URL ルーター', '画面とレコード ID を URL に出す（再読込・戻る・ブックマーク）', '再読込で作業が続けられる', 'M〜L'],
             ['7', '再ログイン時の利用者確認', '401 の後に別の利用者でログインしたら draft の扱いを確かめる', '記録者の取り違えを防ぐ', 'S'],
             ['8', 'Context の分割', '認証・データ・編集・画面を別の Context に分け、api を useMemo', '再描画の範囲を狭める', 'M'],
         ], ['c', 'nw', '', '', 'c'], ['7mm', '34mm', None, '40mm', '11mm']) +
         '<div class="note">規模は目安（S：1 日程度、M：数日、L：1 週間以上）。改善案はどれも未実施です。</div>')

FILES = ['frontend/src/state/AppContext.tsx', 'frontend/src/state/screens.ts', 'frontend/src/App.tsx', 'frontend/src/form/FormContext.tsx', 'frontend/src/form/OptionsContext.tsx',
         'frontend/src/form/fields.tsx', 'frontend/src/form/repeat.tsx', 'frontend/src/model/ownership.ts', 'frontend/src/auth/session.ts', 'frontend/src/auth/permissions.ts',
         'frontend/src/auth/localAuth.ts', 'frontend/src/storage/index.ts', 'frontend/src/storage/RemoteStorageAdapter.ts', 'frontend/src/storage/LocalStorageAdapter.ts',
         'frontend/src/i18n/index.tsx', 'frontend/src/components/layout/TopBar.tsx', 'frontend/src/components/layout/SideNav.tsx', 'frontend/src/components/layout/ScreenFrame.tsx',
         'frontend/src/utils/path.ts', 'frontend/src/main.tsx']
B.append('<h1 id="sA">付録 A　関連するソースファイル</h1>' + table(['ファイル', '行数', '本書の章'], [[C(f.replace('frontend/src/', '')), str(lines(f) or '―'), r] for f, r in zip(FILES, [
    '1・2・3・4', '4', '1・4', '1・2', '1', '2', '2', '2・4', '2', '2', '2', '2', '2', '2', '1・2', '4', '2・4', '4', '1', '1'])], ['', 'n', ''], [None, '16mm', '28mm']) +
    '<p style="font-size:8.5pt">行数は 2026-12-02 時点のソース（frontend/src 配下）。</p>')

X = '''<style>
table.hm, table.tl { table-layout: fixed; font-size: 7.4pt; } table.hm th { font-size: 6.9pt; line-height: 1.2; padding: .8mm .5mm; } table.hm td { padding: .7mm .3mm; }
table.hm tr th:first-child { width: 25mm; }
.arch { font-size: 8.4pt; margin: 2mm 0 1mm; } .ly { border: 1.2px solid #90a4ae; border-radius: 1.5mm; padding: 1.5mm 2mm; background: #fafbfc; }
.lt { font-weight: 700; color: #1f3b57; font-size: 9.4pt; margin-bottom: 1mm; } .lt small { font-weight: 400; color: #5c6e76; font-size: 7.8pt; }
.li { display: flex; flex-wrap: wrap; gap: 1.2mm; } .it { border: 1px solid #c5cae9; background: #fff; border-radius: 1mm; padding: .6mm 1.5mm; line-height: 1.35; }
.li.g5 { display: grid; grid-template-columns: repeat(5, 1fr); } .li.g5 .it { text-align: center; padding: 1.2mm .5mm; border-color: #9fa8da; }
.l-ui { background: #f1f8ff; border-color: #64b5f6; } .l-form { background: #fff8f0; border-color: #ffb74d; } .l-ctx { background: #eef0fb; border: 2px solid #5c6bc0; }
.l-ad .it, .l-br .it, .l-i18n .it { width: 100%; } .l-i18n { background: #faf2fc; border-color: #ce93d8; }
.ar1 { text-align: center; color: #5c6bc0; font-weight: 700; margin: .8mm 0; } .ar2, .ar3 { display: flex; justify-content: space-around; color: #3949ab; font-size: 8pt; margin: 1mm 0; }
.g3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2mm; } table.tl td, table.tl th { padding: .6mm .2mm; font-size: 7pt; line-height: 1.25; } table.tl tr th:first-child { width: 15mm; }
</style>'''
body = X + ''.join(B)
cv = cover('FrontEnd ステータス管理<br>詳細説明書', '仕組み・機能・グローバル状態・画面切替時の状態の引き継ぎ', 'DEV-05', [
    ('対象', 'FrontEnd（React・TypeScript）の状態管理'), ('読者', 'FrontEnd の開発者・アプリ設計者'), ('概要図', 'A3「17 FrontEnd のステータス 概要」'), ('版', '1.0（2026-12-04）')])
print(build('FrontEndステータス管理_詳細説明書_A4縦', 'FrontEnd ステータス管理 詳細説明書', cv, body))
