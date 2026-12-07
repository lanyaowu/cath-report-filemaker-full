"""ソースコード説明書（FrontEnd・BackEnd）A4 縦"""
from common import SRC, build, cover, dot_svg, esc, fig, lines, table, F
import pathlib

# ------------------------------------------------------------------ 全ファイルの役割
DESC = {
 # ---- BackEnd
 'backend-node/src/server.ts': '起動処理。利用者の読込 → DB 接続 → 初期データ → Express の組み立て（cors → json → /api）→ 共通エラー処理 → HTTP/HTTPS 待ち受け・終了処理',
 'backend-node/src/config.ts': '環境変数を読み、設定値（ポート・DB・CORS・認証・TLS など）を 1 か所にまとめる',
 'backend-node/src/auth.ts': '認証の API（/auth/login・me・logout）、トークン検査の authenticate、権限の allow、監査ログの記録 audit()、監査ログ検索 /audit',
 'backend-node/src/security.ts': '依存の無い認証の中核：役割×権限表、PBKDF2 のハッシュ・照合、HMAC 署名トークンの発行・検証、ログイン失敗の制限（LoginThrottle）',
 'backend-node/src/rules.ts': 'レポート保存時の業務ルール：権限・確定ロック・登録履歴（追加のみ）・記録者の付与・version の照合（409）',
 'backend-node/src/routes/api.ts': '業務 API：患者・レポート・変更履歴・マスタ・選択値マスタ・サンプル投入。各 API で権限 → version → ルール → DB → 監査の順に処理',
 'backend-node/src/options.ts': '選択値マスタの入力チェック（コード・表示名・重複・削除不可・標準の分類）と、監査用の変更の要約',
 'backend-node/src/auditDiff.ts': '保存前後の JSON を比べ、変わった項目（パス・前・後）を取り出す。frontend/src/audit/diff.ts と同じ内容',
 'backend-node/src/db.ts': 'MongoDB の接続・コレクション名・索引の作成・_id と id の変換・サンプル投入（seed）・選択値マスタの初期投入',
 'backend-node/src/seed.ts': 'サンプルデータ投入のコマンド（npm run seed）',
 # ---- FrontEnd 起動・全体
 'frontend/src/main.tsx': '起動：多言語の翻訳を開始し、App を描画',
 'frontend/src/App.tsx': '画面の骨組み：ログイン画面／一覧・集計／入力画面の切替、遷移確認・確認ダイアログ・トースト・帳票の表示',
 'frontend/src/config.ts': '実行時の設定（config.js の storageLock・remoteUrl）を読む',
 'frontend/src/styles.css': '全画面のスタイル（配色の CSS 変数・レイアウト・入力欄の状態・帳票）',
 # ---- state
 'frontend/src/state/AppContext.tsx': 'アプリ全体の状態と操作：保存先・ログイン・患者/レポート一覧・draft/original・isDirty・遷移の確認・保存・削除・マスタ・権限',
 'frontend/src/state/screens.ts': '画面の一覧（キー・表示名・対応セクション・レポートが必要か）',
 # ---- form
 'frontend/src/form/FormContext.tsx': 'フォームの結び付け：パス（ドット区切り）で値を読み書き、Scope で相対パス、主画面・確定・変更の判定（useField）',
 'frontend/src/form/fields.tsx': '入力部品：TextF・NumF・DateF・TimeF・SelectF・TextAreaF・CheckF・RadioF・TripleF・DateTimeF、計算表示 Calc、参照リンク RefLink',
 'frontend/src/form/repeat.tsx': '繰り返し項目の追加・削除ボタン（AddRowBtn・DelRowBtn）、連動する配列（Linked）、件数（useCount）',
 'frontend/src/form/OptionsContext.tsx': '選択値マスタを画面に渡す（useOptionMap・useOptionList）',
 # ---- model / types / constants
 'frontend/src/types/model.ts': 'データモデルの型（Patient・CathReport と 9 セクション・Masters・Draft）。病変の連携のしかたをコメントで記載',
 'frontend/src/model/defaults.ts': '既定値の作成（create*）・繰り返しの最大数 LIST_MAX・読込時の整形（normalizeReport・fitList・fitPair・旧データの移行）',
 'frontend/src/model/ownership.ts': '共有項目の主画面の定義（OWNERSHIP 24 件）と ownerOf',
 'frontend/src/model/optionMaster.ts': '選択値マスタの型・初期値・保存済みとの合成・画面に出す選択肢（resolveOptions）・入力チェック・監査用の要約',
 'frontend/src/constants/options.ts': '画面項目と選択肢の定義（40 カテゴリ）。既定値と画面の両方が参照する',
 # ---- storage
 'frontend/src/storage/StorageAdapter.ts': '保存先の共通インターフェース（患者・レポート・マスタ・選択値・監査・変更履歴）',
 'frontend/src/storage/LocalStorageAdapter.ts': 'ブラウザ内（Local Storage）への保存。デモ用。監査ログも端末内に 2,000 件まで',
 'frontend/src/storage/RemoteStorageAdapter.ts': 'サーバー（REST API）への保存。Bearer トークン付与、401→AuthError、エラーの文言の整形',
 'frontend/src/storage/index.ts': '保存先の設定の読み書き（cath.storageSettings）と、設定に応じたアダプターの作成。storageLock で固定',
 # ---- auth / audit / i18n
 'frontend/src/auth/permissions.ts': '役割と権限の表（サーバーと同じ）。画面のボタンの有効/無効に使う',
 'frontend/src/auth/session.ts': 'ログイン情報（トークン・利用者）を sessionStorage に保存（保存先 URL ごと）',
 'frontend/src/auth/localAuth.ts': 'デモ（Local Storage）用のログイン。sample-data/users.json と同じハッシュでブラウザ内照合',
 'frontend/src/audit/diff.ts': '監査ログの差分（backend-node/src/auditDiff.ts と同じ内容）',
 'frontend/src/audit/labels.ts': '項目のパスを日本語の見出しに変換（audit-labels.json）',
 'frontend/src/audit/model.ts': '監査ログの型・操作名・確定解除の印付け（markHistory）・CSV 出力',
 'frontend/src/i18n/index.tsx': '多言語表示の React 側（言語の保存・切替部品 LangSwitch・t()）',
 'frontend/src/i18n/translator.ts': '画面の文言を辞書で置き換える翻訳エンジン（完全一致とパターン、MutationObserver）',
 # ---- components
 'frontend/src/components/common/ui.tsx': '共通部品：Panel・Tabs・Modal・Btn・Toast・Note・Row・Col',
 'frontend/src/components/layout/TopBar.tsx': '上部のバー：保存・新規・印刷・保存先・言語・利用者・ログアウト',
 'frontend/src/components/layout/SideNav.tsx': 'サイドメニュー：画面の切替、状態（入力中/確定）・照合の切替、確定前の確認、登録履歴',
 'frontend/src/components/layout/PatientHeader.tsx': '全画面共通の患者属性ヘッダとカテ履歴',
 'frontend/src/components/layout/ScreenFrame.tsx': '入力画面の枠（確定済み・閲覧のみの帯など）',
 'frontend/src/components/auth/LoginScreen.tsx': 'ログイン画面（Remote はサーバー認証、Local はデモ利用者）',
 'frontend/src/components/dialogs/NewReportDialog.tsx': '新規作成（既存の患者を選ぶ／新しい患者）',
 'frontend/src/components/dialogs/MasterDialog.tsx': 'マスタ（医師・紹介病院・Device）の編集',
 'frontend/src/components/dialogs/OptionMasterDialog.tsx': '選択値マスタの編集（追加・表示名・使用停止・並べ替え・言語別の表示名）',
 'frontend/src/components/dialogs/SettingsDialog.tsx': '保存先の切替（Local Storage／Remote DB）',
 'frontend/src/components/dialogs/AuditDialog.tsx': '監査ログの検索・変わった項目の表・CSV 出力（管理者）',
 'frontend/src/components/dialogs/ReportHistoryDialog.tsx': 'レポートの変更履歴（だれが・いつ・どの項目を）。確定解除後の変更に印',
 'frontend/src/components/print/ReportPrint.tsx': '検査報告書（A4）：適応 → 手技の概要 → 所見 → 治療 → 合併症 → 結論・方針',
 # ---- screens
 'frontend/src/screens/ReportList.tsx': '一覧（施行日・検索・状態・未照合の絞込、開く・削除）',
 'frontend/src/screens/StatsScreen.tsx': '集計（件数・PCI・緊急・確定・照合・病変成功率・D2B 中央値・月別/疾病別/検査項目別）',
 'frontend/src/screens/PatientInfo.tsx': '患者情報入力',
 'frontend/src/screens/CathRecord/CathRecordScreen.tsx': 'カテ記録の画面構成',
 'frontend/src/screens/CathRecord/ExamInfoPanel.tsx': 'カテ記録：検査情報（緊急度・目的・アプローチ・造影剤・時刻・手技時間）',
 'frontend/src/screens/CathRecord/LabsPanel.tsx': 'カテ記録：検査値（基準外ピンク）・身長体重・BSA/BMI・前回からコピー',
 'frontend/src/screens/CathRecord/SidePanels.tsx': 'カテ記録：医師・血行動態・転帰・その他・合併症',
 'frontend/src/screens/CagLvg/CagLvgScreen.tsx': 'CAG/LVG の画面構成',
 'frontend/src/screens/CagLvg/CagTab.tsx': 'CAG：セグメント所見表・側副血行・グラフト・病変枝数（所見から算出）・スコア',
 'frontend/src/screens/CagLvg/LvgTab.tsx': 'LVG：容積・EF の算出、AHA 7 分画の壁運動図、AOG',
 'frontend/src/screens/CagLvg/CatheterPanel.tsx': 'カテーテル：アプローチ・カテーテル 10 項目、カテ記録のアプローチを反映',
 'frontend/src/screens/CagLvg/PastCopy.tsx': '過去の CAG Comment・CAG 所見のコピー',
 'frontend/src/screens/Pci/PciScreen.tsx': 'PCI の画面構成（基本＋9 タブ）',
 'frontend/src/screens/Pci/BasicTab.tsx': 'PCI 基本：結果・合併症・ガイディング/マイクロ/GW・術前検査と投薬',
 'frontend/src/screens/Pci/LesionGrid.tsx': '病変の列（可変・最大 5）を並べる表の部品',
 'frontend/src/screens/Pci/LesionTabs.tsx': '病変形態（ACC/AHA 提案）・Device・Bif/CTO（J-CTO）・Complication の各タブ、QCA 取得',
 'frontend/src/screens/Pci/JpciTab.tsx': 'J-PCI：背景・術前・術後・手技情報、病変成功の自動判定',
 'frontend/src/screens/Pci/BleedingRiskTab.tsx': '出血・血栓リスク（HBR 判定・CREDO-Kyoto・DAPT）',
 'frontend/src/screens/Pci/AmiTab.tsx': 'AMI の時刻と D2B などの計算、時間経過シート',
 'frontend/src/screens/Pci/SearchTab.tsx': '検索用タブ：病変ごとの主要項目を 1 画面に集約',
 'frontend/src/screens/Pci/ReferenceTab.tsx': '参考資料（分岐部の模式図など）',
 'frontend/src/screens/PressureIvus/PressureIvusScreen.tsx': 'Pressure Wire（病変 N 列）と IVUS Lesion N（同じ病変）',
 'frontend/src/screens/ImagesScreen.tsx': '画像：取り込み（1.5MB まで）・種別・方向・対象病変・所見・拡大',
 'frontend/src/screens/PcpsScreen.tsx': 'PCPS：時刻・設定・転帰',
 'frontend/src/screens/Conference/ConferenceScreen.tsx': 'カンファレンス：基本・血行動態・危険因子・他検査・退院処方（多くはカテ記録・LVG と共有）',
 'frontend/src/screens/MaceScreen.tsx': 'MACE：イベント（タブ可変・最大 5）・PCI 後の経過日数',
 'frontend/src/screens/RestudyScreen.tsx': 'Restudy：前回 PCI 病変の取込と再評価',
 # ---- utils
 'frontend/src/utils/calc.ts': '臨床計算：BSA・BMI・LVG 指標・HBR 判定・CREDO-Kyoto・IVUS 派生値・基準外判定',
 'frontend/src/utils/clinical.ts': '臨床の判定：JCS 区分・手技時間・J-CTO・閉塞期間・ACC/AHA 提案・病変成功・確定前の確認',
 'frontend/src/utils/date.ts': '日付：表示形式・年齢・日数差・時間差',
 'frontend/src/utils/path.ts': 'パス操作（getAt・setAt）・深い比較・既定値との合成（mergeDefaults）・値の有無',
 'frontend/src/utils/id.ts': 'ID の生成',
}
DATA = {
 'frontend/src/data/*.json': 'デモ用の初期データ（患者・レポート・マスタ・選択値マスタ・利用者）。sample-data と同じ内容',
 'frontend/src/i18n/en.json・zh-CN.json': '翻訳の辞書（英語・簡体字中国語）',
 'frontend/src/audit/audit-labels.json': '監査ログの項目名の辞書',
}


def L(p):
    return lines(p) or 0


GROUPS = [
    ('BackEnd', [p for p in DESC if p.startswith('backend-node')]),
    ('FrontEnd：起動・状態', [p for p in DESC if p.startswith('frontend/src/') and p.count('/') == 2] + [p for p in DESC if '/state/' in p]),
    ('FrontEnd：フォーム基盤', [p for p in DESC if '/form/' in p]),
    ('FrontEnd：データモデル', [p for p in DESC if '/types/' in p or '/model/' in p or '/constants/' in p]),
    ('FrontEnd：保存層', [p for p in DESC if '/storage/' in p]),
    ('FrontEnd：認証・監査・多言語', [p for p in DESC if '/auth/' in p and 'components' not in p or '/audit/' in p or '/i18n/' in p]),
    ('FrontEnd：共通部品・レイアウト・ダイアログ・帳票', [p for p in DESC if '/components/' in p]),
    ('FrontEnd：画面', [p for p in DESC if '/screens/' in p]),
    ('FrontEnd：ユーティリティ', [p for p in DESC if '/utils/' in p]),
]
tot_fe = sum(L(p) for p in DESC if p.startswith('frontend'))
tot_be = sum(L(p) for p in DESC if p.startswith('backend'))
n_fe = sum(1 for p in DESC if p.startswith('frontend'))
n_be = sum(1 for p in DESC if p.startswith('backend'))


def ftable(paths):
    rows = [[f'<span class="mono">{esc(p.replace("frontend/src/", "").replace("backend-node/src/", ""))}</span>', f'{L(p):,}', esc(DESC[p])] for p in paths]
    return table(['ファイル', '行', '役割'], rows, ['', 'n', ''], ['54mm', '11mm', None])


# ------------------------------------------------------------------ 図
ARCH = dot_svg(f'''digraph G {{ graph [rankdir=TB, fontname="{F}", fontsize=10, nodesep=0.25, ranksep=0.45, bgcolor="transparent"];
 node [shape=box, style="rounded,filled", fontname="{F}", fontsize=9.5, fillcolor=white, color="#7f939c", margin="0.12,0.05"];
 edge [fontname="{F}", fontsize=8.5, color="#5d7b86", fontcolor="#33515c", arrowsize=0.7];
 subgraph cluster_fe {{ label=<<B>FrontEnd</B>（frontend/・React 18 SPA）>; style="rounded,filled"; fillcolor="#f2f7fc"; color="#8fb3da";
   ui [label="画面\\nscreens・components", fillcolor="#e3eefa"]; st [label="状態\\nstate/AppContext", fillcolor="#d7e7f7"];
   fm [label="フォーム基盤\\nform/"]; md [label="モデル・計算\\ntypes・model・utils"]; sa [label="保存層\\nstorage/", fillcolor="#fdf1e2", color="#d08a3a"]; }}
 ls [label="Local Storage\\n（デモ）", shape=cylinder, fillcolor="#fdf1e2", color="#d08a3a"];
 subgraph cluster_be {{ label=<<B>BackEnd</B>（backend-node/・Node.js＋Express）>; style="rounded,filled"; fillcolor="#f3faf4"; color="#9fc8a8";
   mw [label="認証\\nauth.ts・security.ts", fillcolor="#e6f3e8"]; api [label="業務 API\\nroutes/api.ts", fillcolor="#e6f3e8"]; ru [label="ルール\\nrules・options・auditDiff"]; db [label="DB 接続\\ndb.ts"]; }}
 mg [label="MongoDB 7", shape=cylinder, fillcolor="#eaf3ec", color="#4c9a5a"];
 ui -> fm -> st; ui -> st; st -> md [dir=both, style=dashed]; st -> sa; sa -> ls [label="local"]; sa -> mw [label="HTTP/JSON\\n/api", color="#c9772e", fontcolor="#c9772e", penwidth=1.6];
 mw -> api; api -> ru; api -> db; db -> mg; {{rank=same; mw; api; ru; db;}} }}''')

FE_LAYER = dot_svg(f'''digraph G {{ graph [rankdir=TB, fontname="{F}", nodesep=0.18, ranksep=0.32, bgcolor="transparent"];
 node [shape=box, style="rounded,filled", fontname="{F}", fontsize=9, fillcolor=white, color="#8fb3da", margin="0.1,0.04", width=1.6];
 edge [color="#7f939c", arrowsize=0.6];
 main [label="main.tsx\\n翻訳開始・描画", fillcolor="#eef5fc"]; app [label="App.tsx\\n骨組み・ダイアログ", fillcolor="#eef5fc"];
 prov [label="AppProvider\\n（state/AppContext）", fillcolor="#d7e7f7"];
 login [label="LoginScreen"]; list [label="ReportList・StatsScreen"]; lay [label="TopBar・SideNav\\nPatientHeader・ScreenFrame"];
 formp [label="FormProvider\\n（form/FormContext）", fillcolor="#e3eefa"]; scr [label="入力画面 10\\n（screens/）"];
 fields [label="入力部品\\nform/fields・repeat"]; opt [label="OptionsContext\\n選択値"];
 util [label="utils/・model/\\n計算・判定・既定値", fillcolor="#f6f8fa"]; store [label="storage/\\nLocal・Remote", fillcolor="#fdf1e2", color="#d08a3a"];
 main -> app -> prov; prov -> login; prov -> list; prov -> lay; prov -> formp -> scr -> fields; fields -> opt [style=dashed];
 scr -> util [style=dashed]; prov -> store; prov -> util [style=dashed];
 {{rank=same; login; list; lay; formp;}} }}''')

SAVE_SEQ = '''<table>
<tr><th class="c">#</th><th>場所</th><th>処理（ソース）</th></tr>
<tr><td class="c">1</td><td>画面</td><td>保存ボタン → <code>AppContext.save()</code>。権限 <code>can('edit')</code> を確認、必須（患者 ID・氏名・施行日）を確認</td></tr>
<tr><td class="c">2</td><td>画面</td><td>患者が変わったか（新規または <code>deepEqual</code> で差あり）を判定。登録履歴に「保存（画面名）」を 1 件追加</td></tr>
<tr><td class="c">3</td><td>画面</td><td>患者が変わっていれば <code>adapter.savePatient()</code>、続けて <code>adapter.saveReport()</code>（別々の 2 回の保存）</td></tr>
<tr><td class="c">4</td><td>通信</td><td><code>RemoteStorageAdapter</code> が <code>PUT /api/reports/:id</code>（Bearer トークン・version 付き）</td></tr>
<tr><td class="c">5</td><td>サーバー</td><td><code>authenticate</code>：トークンを検証（不正・期限切れは 401）。役割は users.json の最新を使う</td></tr>
<tr><td class="c">6</td><td>サーバー</td><td><code>upsertReport</code>：必須（patientRef・header・id）→ 患者の存在（400）→ <code>requirePermission(edit)</code>（403）</td></tr>
<tr><td class="c">7</td><td>サーバー</td><td><code>checkVersion</code>（不一致 409）→ <code>checkReportSave</code>（確定・照合の権限 403、確定ロック・履歴の改変 409）→ <code>stampHistory</code></td></tr>
<tr><td class="c">8</td><td>サーバー</td><td><code>replaceOne({_id, version: 旧})</code>。0 件なら他端末が先に更新（409）。新規は <code>insertOne</code></td></tr>
<tr><td class="c">9</td><td>サーバー</td><td><code>audit()</code>：<code>auditDiff(旧, 新)</code> の変わった項目を audit_log に追記。保存後の文書を返す</td></tr>
<tr><td class="c">10</td><td>画面</td><td>返された文書で draft・original を置き換え（<code>loadDraft</code>）、一覧を再取得（<code>refresh</code>）、トースト表示</td></tr></table>'''

API = [
    ('GET', '/health', '不要', '―', '稼働確認'),
    ('POST', '/auth/login', '不要', 'LOGIN／LOGIN_FAILURE／LOGIN_LOCKED', 'ログイン（5 回失敗で 15 分ロック・429）。トークンを返す'),
    ('GET', '/auth/me', 'ログイン', '―', 'ログイン中の利用者'),
    ('POST', '/auth/logout', 'ログイン', 'LOGOUT', 'ログアウトの記録（トークンは期限まで有効）'),
    ('GET', '/audit', 'audit', '―', '監査ログの検索（期間・利用者・操作・対象・件数）'),
    ('GET', '/patients', 'ログイン', '―', '患者一覧（q で ID・氏名・カナを検索）'),
    ('GET', '/patients/:id', 'ログイン', 'VIEW_PATIENT', '患者 1 件'),
    ('POST／PUT', '/patients(/:id)', 'edit', 'CREATE_／UPDATE_PATIENT', '患者の登録・更新（version で同時更新を検知）'),
    ('DELETE', '/patients/:id', 'deletePatient', 'DELETE_PATIENT', '患者の削除（レポートがあれば 409）。画面に削除ボタンは無い'),
    ('GET', '/reports', 'ログイン', '―', 'レポート一覧（from・to・patientRef・status。画像本体は除く）'),
    ('GET', '/reports/:id', 'ログイン', 'VIEW_REPORT', 'レポート 1 件'),
    ('GET', '/reports/:id/history', 'read', '―', '変更履歴（そのレポートと患者の作成・削除・項目が変わった更新）'),
    ('POST／PUT', '/reports(/:id)', 'edit ほか', 'CREATE_／UPDATE_REPORT', 'レポートの保存（業務ルールは 3.4）'),
    ('DELETE', '/reports/:id', 'deleteReport', 'DELETE_REPORT', 'レポートの削除'),
    ('GET', '/masters', 'ログイン', '―', 'マスタ（医師・病院・Device）'),
    ('PUT', '/masters', 'masters', 'UPDATE_MASTERS', 'マスタの保存'),
    ('GET', '/options(/:code)', 'ログイン', '―', '選択値マスタの一覧・1 カテゴリ'),
    ('PUT', '/options/:code', 'masters', 'UPDATE_OPTIONS', '選択値の保存（version・入力チェック・変更前を履歴に）'),
    ('POST', '/admin/seed', 'seed', 'SEED', 'サンプルデータで置換（ALLOW_SEED_API=true のときだけ）'),
]

ENV = [
    ('PORT', '8080', '待ち受けポート'), ('MONGODB_URI', 'mongodb://localhost:27017', 'MongoDB の接続先'), ('MONGODB_DB', 'cathreport', 'データベース名'),
    ('CORS_ORIGIN', 'http://localhost:5173', '画面の配置元（カンマ区切り）'), ('SEED_ON_STARTUP', 'true', '空なら起動時にサンプルを投入'),
    ('SAMPLE_DIR', '../../sample-data', 'サンプル・初期データの場所'), ('BODY_LIMIT', '20mb', '受け取る JSON の上限'),
    ('AUTH_ENABLED', 'true', '認証の有無（false は開発用）'), ('AUTH_SECRET', '（空＝起動ごとに乱数）', 'トークン署名の鍵。本番は必ず設定'),
    ('AUTH_TOKEN_TTL_MIN', '480', 'トークンの有効期間（分）'), ('AUTH_USERS_FILE', 'SAMPLE_DIR/users.json', '利用者の定義ファイル。本番は差し替え'),
    ('ALLOW_SEED_API', 'false', '/admin/seed を許可するか'), ('TLS_CERT_FILE・TLS_KEY_FILE', '（空）', '両方指定で HTTPS'),
    ('TRUST_PROXY', '（未設定）', 'true でリバースプロキシ配下の IP を記録（server.ts）'),
]

# ------------------------------------------------------------------ 本文
B = []
B.append(f'''<h1 class="nobreak" id="c0" style="break-before:page">0　この文書について</h1>
<div class="kv"><b>目的</b><span>心カテーテルレポートシステムのソースコード（FrontEnd・BackEnd）の構成・各ファイルの役割・主な処理の流れを、保守・機能追加を行う開発者向けに説明する。</span>
<b>対象読者</b><span>本システムを保守・拡張する開発者、レビュー担当者</span>
<b>前提知識</b><span>TypeScript、React（関数コンポーネント・Context）、Node.js／Express、MongoDB の基本</span>
<b>対象のソース</b><span>cathreport/frontend/src（{n_fe} ファイル・{tot_fe:,} 行）、backend-node/src（{n_be} ファイル・{tot_be:,} 行）。行数は 2026-12-02 時点のソースから数えた値（JSON のデータを除く）</span>
<b>関連文書</b><span>テストケース説明書（DEV-02）、システム設計仕様書、Domain Model 説明書、データモデル構成図（A3）、アプリ構成図（A3）</span>
<b>表記</b><span><code>等幅</code> はファイル名・関数名・パス。FrontEnd のファイルは frontend/src/、BackEnd は backend-node/src/ からの相対パスで書く</span></div>''')

B.append(f'''<h1 id="c1" class="nobreak" style="margin-top:8mm">1　全体像</h1>
<h2 id="c1-1">1.1　構成</h2>
<p>画面（FrontEnd）はブラウザで動く React の単一ページアプリ（SPA）。データは<b>保存層（StorageAdapter）</b>を通して、デモではブラウザ内（Local Storage）、本番ではサーバー（BackEnd）の REST API に保存する。BackEnd は Node.js＋Express で、認証・権限・業務ルール・監査ログを担い、MongoDB に保存する。</p>
{fig(ARCH, '図 1-1　FrontEnd・BackEnd・保存先の関係', '150mm')}
<h2 id="c1-2">1.2　使用技術と版</h2>
{table(['区分', '技術', '版（package.json）', '用途'], [
 ['FrontEnd', 'React・react-dom', '^18.3.1', '画面（関数コンポーネントと Context）'],
 ['FrontEnd', 'TypeScript', '^5.6.3（導入済み 5.9.3）', '型。<code>npm run typecheck</code>'],
 ['FrontEnd', 'Vite・@vitejs/plugin-react', '^5.4.11・^4.3.4', '開発サーバーとビルド'],
 ['BackEnd', 'Express・cors', '^4.21.1・^2.8.5', 'REST API'],
 ['BackEnd', 'mongodb（公式ドライバ）', '^6.10.0', 'MongoDB への接続'],
 ['BackEnd', 'tsx・TypeScript', '^4.19.2・^5.6.3', '開発時の実行・ビルド'],
 ['DB', 'MongoDB', '7（docker-compose.yml）', '患者・レポート・マスタ・監査ログ'],
 ['テスト', 'node:test（Node.js 標準）', 'Node.js 22', '単体テスト（テストケース説明書を参照）'],
], widths=['18mm', '42mm', '36mm', None])}
<h2 id="c1-3">1.3　ディレクトリ構成</h2>
<pre>cathreport/
├─ frontend/                 画面（React SPA）
│  ├─ public/config.js       実行時の設定（storageLock・remoteUrl）。本番用の例 config.production.example.js
│  ├─ src/                   ソース（2 章）
│  └─ test/                  単体テスト 7 ファイル（54 件）
├─ backend-node/             サーバー（Node.js・Express）
│  ├─ src/                   ソース（3 章）
│  └─ test/                  単体テスト 3 ファイル（18 件）＋ register.mjs
├─ sample-data/              サンプル・初期データ（患者・レポート・マスタ・選択値・利用者・画像）
├─ demo/                     サーバー不要のデモ HTML・画面イメージ
├─ tools/                    資料作成・デモ作成・バックアップ・移行・パスワードのハッシュ作成など
├─ docs/                     資料（A3 図など）
└─ docker-compose.yml        MongoDB 7 の起動</pre>
<h2 id="c1-4">1.4　規模</h2>
<div style="break-inside:avoid">{table(['区分', 'ファイル', '行'], [[g, str(len(ps)), f'{sum(L(p) for p in ps):,}'] for g, ps in GROUPS] + [['<b>合計</b>', f'<b>{len(DESC)}</b>', f'<b>{tot_fe + tot_be:,}</b>']], ['', 'n', 'n'], [None, '22mm', '22mm'])}</div>
<p class="muted" style="font-size:8.4pt">JSON（デモ用データ・翻訳辞書・監査ログの項目名）は含めない。最も大きいのは constants/options.ts（画面項目と選択肢の定義）、state/AppContext.tsx、styles.css。</p>
<h2 id="c1-5">1.5　開発で使うコマンド</h2>
{table(['場所', 'コマンド', '内容'], [
 ['frontend', '<code>npm run dev</code>', '開発サーバー（Vite・http://localhost:5173）'],
 ['frontend', '<code>npm run build</code>', '型チェック＋本番ビルド（dist/）'],
 ['frontend', '<code>npm run typecheck</code>', '型チェックのみ'],
 ['frontend', '<code>npm test</code>', '単体テスト（tsc でビルドして node --test）'],
 ['backend-node', '<code>npm run dev</code>', '開発用サーバー（tsx watch）'],
 ['backend-node', '<code>npm run build</code>・<code>npm start</code>', 'ビルド（dist/）と起動'],
 ['backend-node', '<code>npm run seed</code>', 'サンプルデータの投入'],
 ['backend-node', '<code>npm test</code>', '単体テスト（Node.js の型除去で .ts を直接実行）'],
 ['backend-node', '<code>npm run hash-password</code>', '利用者のパスワードのハッシュを作る'],
 ['ルート', '<code>docker compose up -d</code>', 'MongoDB 7 を起動'],
], widths=['24mm', '52mm', None])}''')

# ---- 2 FrontEnd
B.append(f'''<h1 id="c2">2　FrontEnd（frontend/src）</h1>
<h2 id="c2-1">2.1　層と依存の向き</h2>
<p>画面は「画面 → フォーム基盤 → アプリ状態 → 保存層」の向きに依存する。計算・判定・既定値（utils・model）は React に依存しない純粋な関数で、画面・状態・帳票・テストから共通に使う。</p>
{fig(FE_LAYER, '図 2-1　FrontEnd の主な構成要素と依存', '150mm')}
{table(['層', 'ディレクトリ', '責務'], [
 ['画面', 'screens/・components/', '表示と入力。値は直接持たず、パスでフォーム基盤から読み書きする'],
 ['フォーム基盤', 'form/', 'パス指定の入力部品、Scope（相対パス）、主画面・確定・変更の判定、繰り返し項目'],
 ['アプリ状態', 'state/', '保存先・ログイン・一覧・編集中のデータ（draft）・保存・画面遷移の管理'],
 ['モデル・計算', 'types/・model/・constants/・utils/', '型・既定値・読込時の整形・選択肢の定義・臨床計算と判定'],
 ['保存層', 'storage/', 'Local Storage と REST API を同じインターフェースで切り替える'],
 ['横断', 'auth/・audit/・i18n/', '権限・ログイン情報、監査ログの差分と表示、多言語表示'],
], widths=['24mm', '44mm', None])}
<h2 id="c2-2">2.2　起動と画面の組み立て</h2>
<ol><li><code>main.tsx</code>：保存された言語で翻訳を開始（<code>i18n.start</code>）し、<code>&lt;App/&gt;</code> を描画する。</li>
<li><code>App.tsx</code>：<code>AppProvider</code> の中で、未ログインならログイン画面、<code>list</code>・<code>stats</code> なら一覧・集計、それ以外は <code>FormProvider</code> で包んだ入力画面（<code>RECORD_SCREENS</code>）を表示する。</li>
<li>同じく App.tsx が、遷移の確認（取消／キャンセル）、汎用の確認ダイアログ、トースト、検査報告書（印刷用の重ね表示）を描く。</li>
<li>画面の一覧は <code>state/screens.ts</code> の <code>SCREENS</code>（12 画面。キー・表示名・対応セクション・レポートが必要か）。</li></ol>
<h2 id="c2-3">2.3　アプリ状態（state/AppContext.tsx）</h2>
<p><code>AppProvider</code> がアプリ全体の状態を持ち、<code>useApp()</code> で各画面に渡す。編集は常に<b>写し（draft）</b>に対して行い、保存済み（original）と比べて変更を判定する。</p>
{table(['状態', '内容'], [
 ['settings・adapter', '保存先（local／remote・URL）と、それに応じた StorageAdapter'],
 ['user・tokenRef', 'ログイン中の利用者とトークン（sessionStorage にも保存）'],
 ['patients・reports・masters・optionCategories', '一覧・マスタ・選択値マスタ（refresh で再取得）'],
 ['screen', '表示中の画面（ScreenKey）'],
 ['draft・original・isNew', '編集中の患者＋レポートと、保存済みの内容。新規かどうか'],
 ['isDirty', '<code>isNew || !deepEqual(draft, original)</code>。未保存の変更があるか（ブラウザを閉じる時も警告）'],
 ['pending・highlight', '遷移の確認中の処理と、キャンセル時の黄色表示'],
], widths=['52mm', None])}
{table(['主な操作', '内容'], [
 ['<code>guard(fn)</code>', '未保存の変更があれば確認ダイアログ（pending）を出し、無ければそのまま fn を実行'],
 ['<code>resolvePending(discard)</code>', '取消：draft を original に戻して（新規は破棄）遷移。キャンセル：留まって highlight=true'],
 ['<code>openReport(id)</code>・<code>newReport(patient)</code>', 'guard 経由でレポートを読み込む／新規作成（主治医・紹介元をカテ記録へ写す）'],
 ['<code>save()</code>', '保存（2.3 の下の表、3.4 を参照）'],
 ['<code>deleteReport</code>・<code>clearSection</code>', 'レポートの削除、画面（セクション）の内容のクリア（確定済みは不可）'],
 ['<code>changeSettings</code>・<code>resetSample</code>', '保存先の切替、サンプルデータの投入'],
 ['<code>saveMasters</code>・<code>saveOptionCategory</code>', 'マスタ・選択値マスタの保存'],
 ['<code>login</code>・<code>logout</code>・<code>can(p)</code>', 'ログイン・ログアウト・権限の確認（画面の表示用。最終判断はサーバー）'],
 ['<code>form</code>（FormApi）', 'FormProvider に渡す値：value／original／set／setMany／highlight／readOnly／screen。確定済み・閲覧のみは readOnly。確定中でも <code>report.status・verified・header.registrant</code> は変更可（UNLOCKED）'],
], widths=['52mm', None])}
<h3>保存の流れ（画面からサーバーまで）</h3>{SAVE_SEQ}
<h2 id="c2-4">2.4　フォーム基盤（form/）</h2>
<p>入力部品は<b>パス（ドット区切り）だけ</b>を受け取り、値の取得・更新・変更判定・読み取り専用の判定を <code>useField</code> が行う。画面のコードに状態の受け渡しを書かずに済む。</p>
<pre>&lt;Scope path="report.cathRecord.exam"&gt;          // 以下の相対パスの起点
  &lt;NumF path="fluoroTime" label="透視時間" unit="分" /&gt;   // → report.cathRecord.exam.fluoroTime
  &lt;TextF path="/report.header.cineNo" label="Cine No" /&gt;   // "/" で始まると絶対パス
&lt;/Scope&gt;</pre>
{table(['useField が返す値', '判定'], [
 ['value・set', '<code>getAt(form.value, パス)</code> と <code>form.set(パス, 値)</code>'],
 ['changed', '<code>form.highlight</code> が true（遷移の確認で「キャンセル」）のときだけ、original と違えば true → 黄色表示'],
 ['ref', '<code>ownerOf(パス)</code> の主画面に表示中の画面が含まれなければ参照表示（編集不可、「〇〇で編集 →」）'],
 ['readOnly', '確定済み・閲覧のみ（form.readOnly）または参照表示'],
], widths=['40mm', None])}
{table(['部品（fields.tsx・repeat.tsx）', '用途'], [
 ['TextF・NumF・DateF・TimeF・TextAreaF', '文字・数値・日付・時刻・複数行'],
 ['SelectF・RadioF・CheckF', '選択（選択値マスタ／定義の選択肢）・ラジオ・チェック'],
 ['TripleF・DateTimeF', '収縮期/拡張期/平均の 3 欄、日付＋時刻'],
 ['Calc・RefLink・Fld', '計算値の表示（保存しない）、主画面へのリンク、ラベル付きの行'],
 ['AddRowBtn・DelRowBtn・Linked・useCount', '繰り返し項目の追加・削除（LIST_MAX まで）、同じ番号で一緒に増減する配列（Pressure Wire と IVUS）'],
], widths=['62mm', None])}''')

B.append(f'''<h2 id="c2-5">2.5　データモデル（types/・model/・constants/）</h2>
<ul><li><b>types/model.ts</b>：<code>Patient</code>、<code>CathReport</code>（管理情報＋9 セクション：cathRecord・cagLvg・pci・pressureIvus・pcps・conference・mace・images・restudy）、<code>Masters</code>、編集単位 <code>Draft = {{patient, report}}</code>。</li>
<li><b>constants/options.ts</b>：画面項目と選択肢の定義（40 カテゴリ）。<b>既定値の生成と画面の描画が同じ定義を参照</b>するため、項目の追加はここが起点になる。</li>
<li><b>model/defaults.ts</b>：<code>createEmptyPatient</code>・<code>createEmptyReport</code> と各セクションの create*、<code>LIST_MAX</code>（側副血行 5・グラフト 4・ガイディング 5・マイクロ 4・GW 5・病変 5・Pressure 5・Device 10・MACE 5）、画面クリア用の <code>SECTION_FACTORIES</code>。</li>
<li><b>読込時の整形</b> <code>normalizeReport</code>：①既定値と合成（<code>mergeDefaults</code>：欠けた項目を補い、既存の値・未知の項目は残す）→ ②繰り返し項目を可変長に（<code>fitList</code>：末尾の空を除き途中の空は残す。最低 1 件。最大数を超えた旧データは消さない／<code>fitPair</code>：Pressure と IVUS の数をそろえる）→ ③旧データの移行（J-PCI の既往歴 → カテ記録、Age of Occlusion → 閉塞期間）。<b>DB の移行スクリプトなしで旧形式を読める</b>。</li>
<li><b>model/ownership.ts</b>：共有項目の主画面（OWNERSHIP 24 件。例：危険因子はカテ記録が主、J-PCI・カンファレンスは参照）。</li>
<li><b>model/optionMaster.ts</b>：選択値マスタ。<code>mergeWithDefaults</code>（保存済み＋新カテゴリは初期値、標準の分類は常にプログラムの定義）、<code>resolveOptions</code>（使用停止を除き並び順に従う。保存済みの値は停止中でも表示）、<code>validateCategory</code>（サーバーの options.ts と同じ規則）。</li></ul>
<h2 id="c2-6">2.6　保存層（storage/）</h2>
<p><code>StorageAdapter</code> は患者・レポート・マスタ・選択値・監査・変更履歴の読み書き 15 種類のメソッドを定める。<code>createAdapter(settings)</code> が設定に応じて実装を選ぶ（config.js の <code>storageLock</code> があれば固定）。</p>
{table(['', 'LocalStorageAdapter（デモ）', 'RemoteStorageAdapter（本番）'], [
 ['保存先', 'ブラウザの Local Storage（cath.patients・cath.reports・cath.masters・cath.optionMasters・cath.audit）', 'REST API（/api）→ MongoDB'],
 ['認証', 'localAuth.ts（デモ利用者・ブラウザ内照合）', 'サーバー（Bearer トークン）。401 は AuthError → ログイン画面'],
 ['同時更新の検知', '選択値マスタのみ version を照合（患者・レポートは照合しない）', 'サーバーが version を照合（409）'],
 ['監査ログ', '端末内に 2,000 件まで（古い順に削除）', 'audit_log（削除しない）'],
 ['エラー', '―', '400・403・409・429 はサーバーの文言をそのまま、他は「サーバーエラー」'],
], widths=['24mm', None, None])}
<div class="note">Local Storage はデモ・説明用。患者情報を端末に残さないため、本番は <code>public/config.js</code> で <code>storageLock: 'remote'</code> にする（config.production.example.js）。</div>''')

B.append(f'''<h2 id="c2-7">2.7　画面（screens/）</h2>
<p>各画面は <code>&lt;Scope path="report.セクション"&gt;</code> の中で入力部品を並べる構成で、値や保存の処理は持たない。計算・判定は utils を呼ぶ。</p>
{ftable([p for p in DESC if '/screens/' in p])}
<h2 id="c2-8">2.8　共通部品・レイアウト・ダイアログ・帳票（components/）</h2>
{ftable([p for p in DESC if '/components/' in p])}
<h2 id="c2-9">2.9　計算・判定（utils/）</h2>
<p>React に依存しない関数で、画面・帳票・確定前の確認・テストから共通に使う。<b>clinical.ts は Thymeleaf 版（Java）と同じ規則</b>をコメントに明記している（変更時は両方を直す）。</p>
{table(['関数', 'ファイル', '内容'], [
 ['bsa・bmi', 'calc', 'DuBois 式の BSA、BMI'], ['lvgDerived', 'calc', 'EDV・ESV・BSA・HR から SV・EF・CO・各 Index'],
 ['judgeHbr・credoScore', 'calc', 'J-HBR（主要 1 以上または副次 2 以上）、CREDO-Kyoto の点数と区分'],
 ['ivusDerived・isAbnormal', 'calc', 'プラーク CSA・面積率・偏心率、基準範囲外の判定（ピンク表示）'],
 ['jcsBand・jcsBandFromPct', 'clinical', 'AHA 分類・QCA の % → JCS 区分（区間の上限で対応付け、QCA を優先）'],
 ['procedureMinutes', 'clinical', '手技時間（日付をまたぐ場合を含む）'],
 ['jctoScore・durationFromAge', 'clinical', 'J-CTO スコア（5 項目すべて回答で合計）、旧 Age of Occlusion から閉塞期間'],
 ['accAhaSuggest・lesionSuccessSuggest', 'clinical', 'ACC/AHA Type の提案、病変成功（術後 ≤25% かつ TIMI 3）'],
 ['confirmWarnings・confirmMismatches', 'clinical', '確定前の確認：未入力の項目、自動判定との食い違い'],
 ['ageAt・diffDays・diffMinutes', 'date', '年齢・日数差・時間差（AMI・PCPS・MACE）'],
 ['getAt・setAt・deepEqual・mergeDefaults・hasAnyValue', 'path', 'パス操作（setAt は元を変えない）・比較・既定値との合成・値の有無'],
], widths=['56mm', '14mm', None])}
<h2 id="c2-10">2.10　認証・監査・多言語（auth/・audit/・i18n/）</h2>
<ul><li><b>auth/permissions.ts</b>：役割×権限の表（サーバーの security.ts と同じ内容）。画面ではボタンの無効化に使う。</li>
<li><b>auth/session.ts</b>：トークンと利用者を sessionStorage に保存（タブを閉じると消える。保存先 URL ごと）。</li>
<li><b>audit/diff.ts</b>：保存前後の差分（サーバーの auditDiff.ts と同じ内容）。version・更新日時・登録履歴・画像本体は除外、値は 200 文字、変更は 1,000 件まで。</li>
<li><b>audit/model.ts・labels.ts</b>：操作名、確定解除の印（markHistory）、CSV（BOM 付き）、パスの日本語見出し。</li>
<li><b>i18n/translator.ts</b>：画面に出た日本語を辞書（en.json・zh-CN.json）で置き換える方式。完全一致とパターン（可変部分つき）。<code>MutationObserver</code> で描画のたびに訳す。画面のコードは日本語のまま書ける。</li></ul>''')

# ---- 3 BackEnd
B.append(f'''<h1 id="c3">3　BackEnd（backend-node/src）</h1>
<h2 id="c3-1">3.1　起動と処理の順</h2>
<ol><li><code>loadUsers()</code>：利用者の定義（users.json）を読む。</li>
<li><code>connect()</code>：MongoDB に接続し、索引を作る（<code>ensureIndexes</code>）。</li>
<li><code>SEED_ON_STARTUP</code> なら空のときサンプルを投入。<code>seedOptionMasters()</code> は毎回：無いカテゴリだけ追加し、標準の分類はプログラムの定義に合わせる。</li>
<li>Express を組み立てる：<code>cors</code> → <code>express.json</code>（上限 20mb）→ <code>/api</code> に <code>authenticate</code> → <code>authApi</code> → <code>api</code>。</li>
<li>共通のエラー処理：JSON の形式不正 400、大きすぎ 413、それ以外 500（詳細はサーバーのログ）。業務ルール違反（<code>RuleError</code>）は各 API で {{error}} を返す。</li>
<li><code>TLS_CERT_FILE</code>・<code>TLS_KEY_FILE</code> があれば HTTPS、無ければ HTTP で待ち受け。SIGINT・SIGTERM で DB を閉じて終了。</li></ol>
<pre>リクエスト → cors → express.json → authenticate（GET /health・POST /auth/login 以外はトークン必須：401）
          → authApi（/auth/*・/audit）→ api（業務 API：allow / requirePermission で 403）
          → rules（checkVersion・checkReportSave：409）→ MongoDB → audit()（audit_log に追記）→ 応答</pre>
<h2 id="c3-2">3.2　ファイル別の役割</h2>
{ftable([p for p in DESC if p.startswith('backend')])}
<h2 id="c3-3">3.3　API 一覧（/api）</h2>
{table(['メソッド', 'パス', '必要な権限', '監査', '内容'], [[a, f'<span class="mono">{b}</span>', c, d, e] for a, b, c, d, e in API], ['nw', '', '', '', ''], ['17mm', '34mm', '21mm', '36mm', None])}
<p style="font-size:8.4pt">「ログイン」はトークンがあればよい（役割は問わない）。権限の名前は security.ts の <code>PERMISSIONS</code>。</p>
<h2 id="c3-4">3.4　レポート保存の業務ルール（rules.ts）</h2>
{table(['関数', '規則', '違反時'], [
 ['requirePermission(edit)', '閲覧（viewer）は保存できない', '403'],
 ['checkVersion', '新規は 0。既存は送られた version が保存済みと一致すれば +1。不一致・未指定は他端末の更新とみなす', '409'],
 ['checkReportSave', '状態（入力中⇄確定）を変えるには confirm、照合を変えるには verify の権限', '403'],
 ['checkReportSave', '確定のまま保存する場合、状態・照合・登録者・履歴・version・更新日時以外は変更不可（確定ロック）', '409'],
 ['checkReportSave', '登録履歴は追加のみ（既存の削除・書き換えは不可）', '409'],
 ['stampHistory', '今回追加された履歴の記録者をログイン利用者に置き換える。追加が無ければ 1 件追加', '―'],
], ['', '', 'c'], ['38mm', None, '14mm'])}
<p>保存は <code>replaceOne({{_id, version: 旧 version}})</code> で行い、0 件なら直前に他端末が保存したとみなして 409 を返す（checkVersion との二重の確認）。</p>
<h2 id="c3-5">3.5　認証と権限（security.ts・auth.ts）</h2>
{table(['項目', '仕様'], [
 ['パスワード', 'PBKDF2-HMAC-SHA256。形式 <code>pbkdf2_sha256$反復回数$salt$hash</code>（既定 120,000 回）。比較は timingSafeEqual'],
 ['トークン', '<code>Base64URL(JSON{{sub,name,roles,exp}}).HMAC署名</code>。鍵は AUTH_SECRET（未設定なら起動ごとに乱数＝再起動で全員ログアウト）。有効 480 分'],
 ['検査', '署名・期限・形式を検証。役割は users.json の最新の定義で上書き（定義から消えた利用者は 401）'],
 ['ログイン失敗', 'LoginThrottle：5 回失敗で 15 分ロック（429）。回数はメモリ上（再起動で消える）'],
 ['ログアウト', '監査ログに記録するだけ。トークンはサーバーに保存しないため期限まで有効（画面側で破棄）'],
], widths=['26mm', None])}
{table(['権限', '管理者', '医師', '秘書', '閲覧'], [
 ['read（閲覧）', '○', '○', '○', '○'], ['edit（入力・保存）', '○', '○', '○', '―'], ['confirm（確定・確定解除）', '○', '○', '―', '―'],
 ['verify（照合）', '○', '○', '―', '―'], ['deleteReport（レポート削除）', '○', '○', '―', '―'], ['deletePatient（患者削除）', '○', '―', '―', '―'],
 ['masters（マスタ・選択値）', '○', '―', '―', '―'], ['seed（サンプル投入）', '○', '―', '―', '―'], ['audit（監査ログ）', '○', '―', '―', '―'],
], ['', 'c', 'c', 'c', 'c'], [None, '18mm', '18mm', '18mm', '18mm'])}
<h2 id="c3-6">3.6　データベース（db.ts）</h2>
{table(['コレクション', '内容', '索引'], [
 ['patients', '患者（_id＝内部 ID）', 'patientId（一意・sparse）、kana'],
 ['cath_reports', 'レポート（1 検査 ＝ 1 文書）', 'patientRef、header.studyDate（降順）、header.cineNo、status＋verified'],
 ['masters', 'マスタ（_id＝"default" の 1 文書）', '―'],
 ['option_categories', '選択値マスタ（_id＝カテゴリコード、選択値は items に埋め込み）', '―'],
 ['option_category_history', '選択値の変更前の内容（保存のたびに 1 件）', 'code＋at（降順）'],
 ['audit_log', '監査ログ（追記のみ）', 'at（降順）、username＋at、targetType＋targetId＋at'],
], widths=['36mm', None, '62mm'])}
<p><code>toDoc</code>・<code>fromDoc</code> で画面の <code>id</code> と MongoDB の <code>_id</code> を変換する。一覧（GET /reports）は画像本体（images.dataUrl）を返さない。</p>
<h2 id="c3-7">3.7　設定（config.ts の環境変数）</h2>
{table(['環境変数', '既定値', '内容'], [[f'<span class="mono">{a}</span>', esc(b), c] for a, b, c in ENV], widths=['46mm', '44mm', None])}
<div class="warn">本番では <b>AUTH_SECRET</b> の設定、<b>AUTH_USERS_FILE</b> の差し替え（サンプル利用者を使わない）、<b>SEED_ON_STARTUP=false</b>、HTTPS（TLS_* またはリバースプロキシ）を行う。</div>''')

# ---- 4 開発の手引き
B.append(f'''<h1 id="c4">4　開発の手引き</h1>
<h2 id="c4-1">4.1　入力項目を追加する手順</h2>
<ol><li><b>型</b>：<code>types/model.ts</code> の該当セクションに項目を追加する。</li>
<li><b>選択肢</b>（選択式の場合）：<code>constants/options.ts</code> に定義を追加する。施設で変えられる選択肢にするならカテゴリ（cat）として追加し、<code>tools/gen_option_masters.ts</code> で sample-data/option-masters.json を作り直す。</li>
<li><b>既定値</b>：<code>model/defaults.ts</code> の create* に既定値を追加する。<b>既存のデータは読込時の <code>mergeDefaults</code> で補われるため、DB の移行は不要</b>。</li>
<li><b>画面</b>：該当画面に入力部品（<code>&lt;TextF path="..."&gt;</code> など）を置く。保存・変更判定・監査ログは自動で働く。</li>
<li><b>共有する項目</b>なら <code>model/ownership.ts</code> に主画面を追加し、他画面では絶対パス（"/report…"）で表示する。</li>
<li><b>帳票・確定前の確認・集計</b>に必要なら <code>components/print/ReportPrint.tsx</code>・<code>utils/clinical.ts</code>・<code>screens/StatsScreen.tsx</code> を直す。</li>
<li><b>表示名</b>：監査ログの項目名（<code>audit/audit-labels.json</code>）、翻訳（<code>i18n/en.json・zh-CN.json</code>）に追加する。</li>
<li><b>テスト</b>：計算・判定・整形を加えたら <code>frontend/test</code> にテストを追加する。</li></ol>
<h2 id="c4-2">4.2　FrontEnd と BackEnd でそろえる規則</h2>
<p>次の規則は両方に同じ内容を実装している。片方だけ直すと、画面の表示とサーバーの判断が食い違う。</p>
{table(['規則', 'FrontEnd', 'BackEnd', '確認するテスト'], [
 ['役割×権限の表', 'auth/permissions.ts', 'security.ts', 'model.test「権限表（サーバーと同じ）」・security.test'],
 ['監査ログの差分', 'audit/diff.ts', 'auditDiff.ts', 'audit.test（FrontEnd 側のみ）'],
 ['選択値マスタの入力チェック', 'model/optionMaster.ts（validateCategory）', 'options.ts（checkOptionItems）', 'optionMaster.test・options.test'],
 ['選択値の監査用の要約', 'model/optionMaster.ts', 'options.ts', '同上「サーバーと同じ形」'],
 ['利用者の定義', 'data/users.json（デモ）', 'sample-data/users.json', '―'],
], widths=['38mm', '44mm', '36mm', None])}
<h2 id="c4-3">4.3　コードの決まりごと</h2>
<ul><li>値は<b>パス</b>で扱い、更新は <code>setAt</code>（元のオブジェクトを変えない）で行う。比較は <code>deepEqual</code>。</li>
<li>画面に業務ルールを書かず、計算・判定は utils に、保存時の強制は BackEnd の rules.ts に置く（画面の判定は表示のため）。</li>
<li>読込時に <code>normalizeReport</code> で整えるので、画面は常に全項目がある前提で書ける。</li>
<li>文言は日本語で書き、翻訳は辞書で行う（コードに英語・中国語を書かない）。コメントも日本語。</li>
<li>繰り返し項目の上限は <code>LIST_MAX</code> で一元管理する。</li></ul>
<h2 id="c4-4">4.4　注意点（ソースから確認した事項）</h2>
{table(['#', '事項', '影響・対応'], [
 ['1', '病変に共通の ID が無く、名前の一致・番号で結び付けている', '病変名を変えると QCA 取得・画像との対応が切れる'],
 ['2', '患者とレポートは別々に保存（トランザクションではない）', 'レポートの保存に失敗しても患者の変更は残る'],
 ['3', '病変数の欄が 3 か所（PCI 基本・J-PCI・CAG）にあり連動しない', '運用でどれを正とするか決める'],
 ['4', 'BackEnd は繰り返し項目の件数の上限を検査しない', '上限は画面だけで守っている。必要なら rules.ts に追加'],
 ['5', '臨床の判定（clinical.ts）は画面側のみ', 'サーバーは確定前の確認を行わない（警告のみの仕様）'],
 ['6', 'Local Storage 版はレポートの同時更新を検知しない', 'デモ専用。本番は Remote に固定'],
 ['7', '検査報告書は選択値をコードのまま印刷する', '表示名・言語に置き換えるには ReportPrint.tsx の改修が必要'],
 ['8', 'コメントに Spring 版・Thymeleaf 版・Java 版の記載が残る（auditDiff・security・rules・clinical など）', '動作には影響なし。サーバーは Node.js 版のみ'],
 ['9', 'README・config.ts が参照する docs/security.md がソース一式に無い', '文書の追加または参照の修正'],
 ['10', 'frontend の tsconfig.test.json（module: commonjs と moduleResolution: bundler）が、導入済みの TypeScript 5.9.3 ではエラーになり <code>npm test</code> が始まらない', 'テストケース説明書 2.3 を参照。moduleResolution の変更が必要'],
], ['c', '', ''], ['8mm', None, '68mm'])}''')

# ---- 付録
allrows = sorted(DESC)
B.append(f'''<h1 id="ca">付録 A　全ファイル一覧</h1>
<p>JSON 以外の {len(DESC)} ファイル。行数は 2026-12-02 時点。</p>
{table(['ファイル', '行', '役割'], [[f'<span class="mono" style="font-size:7.2pt;word-break:break-all">{esc(p)}</span>', f'{L(p):,}', esc(DESC[p])] for p in allrows], ['', 'n', ''], ['62mm', '11mm', None])}
<h3>データ・辞書（JSON）</h3>
{table(['ファイル', '内容'], [[f'<span class="mono">{esc(k)}</span>', v] for k, v in DATA.items()], widths=['66mm', None])}''')

body = '\n'.join(B)
cv = cover('ソースコード説明書', 'FrontEnd（React）・BackEnd（Node.js／Express）', 'DEV-01', [
    ('対象', f'frontend/src {n_fe} ファイル・{tot_fe:,} 行<br>backend-node/src {n_be} ファイル・{tot_be:,} 行'),
    ('内容', '全体像／FrontEnd の構成と処理／BackEnd の構成と API／開発の手引き／全ファイル一覧'),
    ('対象読者', '保守・機能追加を行う開発者'), ('版', '1.0（2026-12-02）')])
print(build('ソースコード説明書_FrontEnd_BackEnd_A4縦', 'ソースコード説明書（FrontEnd・BackEnd）', cv, body))
