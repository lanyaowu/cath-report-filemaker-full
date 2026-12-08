# 心カテーテルレポート（React + TypeScript / Node.js / MongoDB）

参考画面イメージ（一覧・カテ記録・CAG/LVG・PCI 各タブ・Pressure/IVUS・PCPS・カンファレンス・MACE）を元にした心カテーテルレポートシステムです。
参考画面の無い「患者情報入力」「LVG」「画像」「Restudy」「集計」は、日本循環器学会の報告書項目・J-PCI レジストリ項目を参考に推測して作成しています。

```
cathreport/
├─ frontend/          React 18 + TypeScript + Vite（UI・永続化切替）
├─ backend-node/      Node.js + Express + MongoDB（TypeScript）
├─ sample-data/       サンプルデータ（患者8名・レポート9件・マスタ）
├─ docs/
│   ├─ ER.md          ER図（Mermaid）＋画面間共有項目の一覧
│   ├─ er.svg / er.png                 ER図（縦長）
│   ├─ er_landscape.svg / er_landscape.png  ER図（横長・印刷向け）
│   ├─ er.html        ER図ビューア（Mermaid）
│   ├─ fields.md      全入力項目一覧（1,058 項目・自動生成）
│   └─ api.md         REST API 仕様
├─ tools/gen_sample_data.py   サンプルデータ生成スクリプト
├─ tools/gen_er_diagram.py    ER図(SVG/PNG)生成（ER.md → Graphviz）
└─ docker-compose.yml         MongoDB
```

## 同時編集：入力画面ごとの編集ロックと保存時のマージ（2026/12/07）

権限の違う複数の利用者が同じレポートを同時に入力するときの決まり。

| 場面 | 動き |
|---|---|
| 同じレポートの**同じ入力画面**を 2 人が開く | 後から開いた人は**編集できない**。赤いメッセージ「〇〇 さんが「カテ記録」を編集中のため、この画面は編集できません（参照のみ）」、画面上部にロックの帯、全項目が参照のみ、サイドメニューのその画面に 🔒。先の人が画面を離れると**自動で**編集できるようになる（最大 10 秒）。同じ利用者の別タブも別の編集者として扱う（「あなた（別のタブ・端末）が…」） |
| 同じレポートの**違う入力画面**を 2 人が開く | 両方とも編集できる。画面上部に「このレポートを同時に編集中：〇〇（PCI）」。保存すると**変えた項目だけ**が最新の内容に重ねられ（マージ）、相手の変更も残る（「保存しました（他の利用者の保存 1 回分とマージしました）」） |
| どの画面からも変えられる項目（登録者・状態・照合など）を 2 人が別の値に変えた | 後の保存で「同じ項目が他の利用者に変更されています」のダイアログ（項目・開いた時・相手の値・自分の入力）。「自分の入力で保存」「相手の値を残して保存」「キャンセル」から選ぶ。衝突していない項目はどちらでも保存される |

- 編集ロックの対象：患者情報入力・カテ記録・CAG/LVG・Restudy・PCI・Pressure/IVUS・画像・PCPS・カンファレンス・MACE（一覧・集計は対象外）。新規（未保存）・確定済み・閲覧のみの利用者はロックを取らない。
- ロックは画面を開いている間 30 秒ごとに延長し、画面を離れる・レポートを替える・ログアウト・タブを閉じると外す。延長が止まると 90 秒で切れる（`EDIT_LOCK_TTL_SEC`）。
- 画面を開いた後に他の人が別の画面を保存していた場合、ロックの延長のときに最新の内容を取り込む（自分の未保存の変更は残す）。
- サーバーでも守る：他の人がロック中の画面の項目は保存できない（409）。削除されたレポートへの保存は 409（新規として作り直さない）。確定ロック・権限の検査は従来どおり。
- API（Node）：
  - `PUT /api/reports/:id/locks/:screen`（body `{ sessionId }`）ロックの取得・延長。取れなければ 409 と `holder`。応答に `version`・`others`（同じレポートの他の編集者）
  - `DELETE /api/reports/:id/locks/:screen?sessionId=` ロックを外す、`GET /api/reports/:id/locks` 編集中の一覧
  - `PATCH /api/reports/:id`・`PATCH /api/patients/:id`（body `{ baseVersion, changes: [{ path, before, after }], resolve?: 'mine'|'theirs', screen, sessionId, history }`）変わった項目だけを保存。同じ項目が衝突すれば 409 と `conflicts`
  - 新規作成は従来どおり `PUT`（文書全体）
- MongoDB：コレクション `edit_locks`（`expiresAt` に TTL 索引）。
- Local Storage 版（デモ）：同じブラウザのタブ間で同じ仕組み（ロックは `cath.editLocks`、レポート・患者に `version`）。
- ソース：backend-node/src/locks.ts・merge.ts・routes/api.ts、frontend/src/utils/merge.ts・state/AppContext.tsx・storage/*.ts・components/dialogs/ConflictDialog.tsx・components/layout/ScreenFrame.tsx・SideNav.tsx。テスト：backend-node/test/merge.test.ts・frontend/test/merge.test.ts。

## 認証・権限（本番運用の前に docs/security.md を必ず読む）

- **ログインが必要**です（Remote DB はサーバーで認証、Local Storage はデモ用の利用者でブラウザ内で照合）。デモ用の利用者：`admin / demo-admin`（管理者）、`yamada / demo-yamada`（医師）、`hisho / demo-hisho`（秘書）、`etsuran / demo-etsuran`（閲覧）。
- 役割ごとに、入力・確定・照合・削除・マスタ編集を制御します。確定ロック・同時更新の検知（version）・登録履歴の保護は**サーバーでも検査**します。
- 操作は監査ログ（`GET /api/audit`、管理者のみ）に記録します。
- 患者・レポートの保存では、**変わった項目ごとの変更前・変更後**も記録します。トップバーの「監査ログ」（管理者のみ）と、サイドメニューの「項目ごとの変更履歴」で確かめられます（詳細は docs/security.md の 4 章）。
- `POST /api/admin/seed`（全データ置換）は既定で無効（`ALLOW_SEED_API=true` で有効）。
- 本番では `frontend/dist/config.js` を `config.production.example.js` の内容にして、保存先を Remote DB に固定します。
- バックアップ：`tools/backup/mongo_backup.sh`。テスト：`backend-node` と `frontend` で `npm test`。

## 優先度「高」の不足項目への対応（2026/11）

`docs/design/missing_items.pdf` の優先度「高」9 件を、React 版（フロントエンド）・Node.js 版（バックエンド）に実装しました。

| No | 内容 | 主な場所 |
|---|---|---|
| G-01 | 既往歴・併存症（心筋梗塞・心不全・PCI・CABG・腎不全・COPD・AAA/PAD）をカテ記録で記録。J-PCI タブは参照 | カテ記録（危険因子）・`cathRecord.risk` |
| G-08 | 手技の開始・終了時刻と手技時間（自動計算） | カテ記録（検査情報）・`cathRecord.exam.startTime/endTime` |
| G-15 | 狭窄度の JCS 標準区分（AHA を区間の上限で対応付け、QCA 実測値を優先） | CAG のセグメント表・検査報告書 |
| G-25 | 病変ごとの閉塞期間・J-CTO 5 項目とスコア | PCI（Bif/CTO）・`pci.lesions[].cto.duration/jcto` |
| G-26 | ACC/AHA Type の自動提案（「適用」で反映） | PCI（病変形態） |
| G-27 | 病変成功の自動判定（術後 ≤25% かつ TIMI 3） | PCI（J-PCI） |
| G-35 | 合併症（全検査共通） | カテ記録・`cathRecord.complications` |
| G-40 | 確定前の確認（未入力の必須項目・自動判定との食い違い。警告のみ） | サイドメニューの「確定」 |
| G-41 | 検査報告書（A4） | 上部の「🖨 検査報告書」 |

- 判定の規則は `frontend/src/utils/clinical.ts`（テスト：`frontend/test/clinical.test.ts`）。
- **既存データの移行**：画面は読込時に旧形式（J-PCI の既往歴、Age of Occlusion）を自動で移すため、そのままでも動きます。DB のデータも揃える場合：
  - MongoDB：`mongosh "mongodb://localhost:27017/cathreport" tools/migrate/mongo_v4_history.js`

## 繰り返し項目の可変化（2026/11/23）

次の項目は、行（列）の数を入力に合わせて増減できるようにしました。最大数を超えては追加できません。

| 画面 | 項目 | 最大 |
|---|---|---|
| CAG/LVG | Collaterals | 5 行 |
| CAG/LVG | Bypass Grafts | 4 行 |
| PCI（基本） | ガイディングカテーテル | 5 行 |
| PCI（基本） | マイクロカテーテル | 4 行 |
| PCI（基本） | ガイドワイヤー | 5 行（以前は 10 枠） |
| PCI（全タブ） | Target（病変） | 5 列 |
| Pressure/IVUS | Pressure Wire の病変 | 5 列（以前は 3 列） |
| PCI（Device・検索用） | 病変ごとの Device | 10 件（以前は Device1〜10 の固定枠。2026/11/28） |
| MACE | MACE のタブ | 5 タブ（以前は MACE 1〜5 の固定。2026/11/28） |

- 「＋ 追加」で 1 行（列）ずつ増やす。ボタンに件数（例：3/5）を表示し、最大数で押せなくなる。
- 「✖」でその行（列）を削除し、後ろを前に詰める。入力がある時は確認してから削除する。最後の 1 行は削除せず入力をクリアする。
- PCI の病変は、どのタブ（病変形態・Device・Bif/CTO・Complication など）からでも追加・削除でき、全タブ・J-PCI の病変情報・検索用・基本タブの病変単位治療が同じ数になる。
- 新規レポートは各 1 行（列）から始まる。保存済みのデータは、読み込み時に末尾の空の行を除いて表示する（途中の空の行は病変番号を変えないよう残す）。最大数を超えて入力済みの旧データ（ガイドワイヤーの 6 本目以降など）は消さずに表示し、追加だけできなくなる。
- 実装：`frontend/src/form/repeat.tsx`（追加・削除ボタン。連動する配列は `linked`）、`model/defaults.ts` の `LIST_MAX`・`fitList`・`fitPair`（最大数・読込時の整形）、テスト `frontend/test/lists.test.ts`。

### Pressure Wire の病変と IVUS の Lesion タブの連携（2026/11/23）

- Pressure Wire の病変 N と IVUS の Lesion N は同じ病変として扱う。Lesion タブは Pressure Wire の病変の数だけ（最大 5 つ。以前は Lesion 1〜4 の固定）表示する。
- 追加・削除は連動する：Pressure Wire の「＋ 病変を追加」・タブ横の「＋ Lesion」のどちらでも両方が増え、Pressure Wire の列の「✖」・Lesion タブの「この病変を削除」のどちらでも両方が消えて後ろが詰まる（IVUS の入力も一緒に移る）。
- 病変名は 1 つのデータ（`pressureIvus.pressure[N].lesion`）を共有する。Lesion タブの「対象部位」はこの値を表示・編集し、タブ名にも病変名を出す（例：Lesion 1 LCX#13）。
- 旧データ：Pressure Wire の病変名が空で IVUS の部位（`lesions[N].site`）だけある時は、読み込み時に部位を病変名へ移す。両方あって違う時は Pressure Wire を優先し、IVUS 側の値は消さずに残す（画面には出さない）。

### 病変（Target）のデータ連携の整理（2026/11/23）

- 画面・タブ間で病変がどうつながっているか（同一・同じ番号・名前の一致・複写/集計の 4 種類）を整理し、データモデルに記載した。
  - `docs/ER.md`：点線（`..`）の関係として連携を追加し、「病変（Target）のデータ連携」の節（病変を表すデータ・連携の一覧・注意点）を追加。ER 図（`docs/er_a3`）は青破線で表示。
  - `frontend/src/types/model.ts`：連携の概要と、target・lesion・site などの項目にコメント。
  - 設計資料：`react_design_A3_diagrams.pdf`（3.1 全体構造に青破線）、`react_design_A4_text.pdf`（3.7 病変のデータ連携）、`shared_data_between_screens.pdf`（9 章）。
- 分かった注意点（未修正）：QCA 取得の照合が「番号を含むか」のため #1 が LCX#13 にも一致する、病変名の書き方が画面ごとに違う、狭窄度・標的病変数が複数の欄にある、など。

### ログイン画面（2026/11/23）

- **保存先にかかわらず、全画面のログイン画面からログイン**します（以前は Remote DB の時だけ小さなダイアログ）。デモ HTML（Local Storage）でも同じです。
- Local Storage（デモ）では、サーバーと同じ利用者定義（`frontend/src/data/users.json`＝`sample-data/users.json`、PBKDF2）でブラウザ内で照合します。ログイン画面にデモ用の利用者（admin・yamada・sato・hisho・etsuran、パスワードは `demo-ユーザー名`）を出し、クリックで入力できます。役割ごとの権限（閲覧者は入力・保存不可など）もそのまま体験できます。
  - これは画面を体験するためのもので、端末内のデータを守る仕組みではありません。本番は `config.js` で保存先を Remote DB に固定し、サーバーで認証します。
- 保存の登録履歴の記録者は、ログイン中の利用者になります（Remote はサーバーでも上書き）。
- 画面右上に利用者名とログアウト。ログアウトでログイン画面に戻ります。
- 画面イメージ集の先頭（00_login.png）にログイン画面を追加しました。
- 実装：`frontend/src/components/auth/LoginScreen.tsx`、`frontend/src/auth/localAuth.ts`、`state/AppContext.tsx`（login・logout・authRequired）。

## 繰り返し項目の追加・画面配置の調整（2026/11/28）

### 繰り返し項目（数は可変・最大数あり）
- **MACE**：タブの数を可変にした（最大 5 タブ）。タブ横の「＋ MACE n/5」で追加（追加したタブを開く）、タブ内右上の「MACE n を削除」で削除し、後ろのタブを前に詰める。入力があるタブは確認してから削除。最後の 1 タブは入力をクリアする。
- **PCI の Device**：病変ごとに Device1〜 の数を可変にした（最大 10）。Device タブでは各病変の列の最後に「＋ Device n/10」、各 Device の右に「✖」。行数は Device が最も多い病変に合わせ、その病変に無い枠は空欄。検索用タブでも同じ一覧を追加・削除できる（以前は Device1〜7 のみ表示）。
- 新規レポートは各 1 件から始まる。保存済みのデータは読み込み時に末尾の空の Device 枠・空の MACE タブを除く（途中の空は番号を変えないよう残す）。データの移行は不要。
- 実装：`model/defaults.ts`（`LIST_MAX.devices`・`LIST_MAX.mace`、`createDeviceItem`、`fitLists`）、`screens/MaceScreen.tsx`、`screens/Pci/LesionTabs.tsx`（DeviceTab）・`SearchTab.tsx`、`form/repeat.tsx`（`AddRowBtn` に追加後の処理 `onAdded`）。テスト：`frontend/test/lists.test.ts`。

### 画面配置
- **カテ記録**：
  - 検査値・危険因子：AST〜CRP を 2 列（AST〜Alb／Cr〜CRP）にした。
  - 主治医・術者・紹介医：主治医と外来主治医、紹介病院と紹介医を横並びにして高さを約半分に。その下に「転帰および予後など」を移動。
  - 「その他」は Hemodynamics の下へ移し、高さを約 1/3 に。「合併症（全検査共通）」はその下に詰めて上へ移動。
- **PCI（Complication）**：病変の表の幅を病変の数に合わせ（1 病変 170px）、右の Patient complication・Treatment to patient との間の空白を少なくした（以前は最大 5 病変分の空の列があった）。`LesionGrid` の `fitWidth`。
- 実装：`screens/CathRecord/CathRecordScreen.tsx`・`SidePanels.tsx`・`LabsPanel.tsx`、`screens/Pci/LesionGrid.tsx`・`LesionTabs.tsx`、`styles.css`。

### 配色（臨床システム風）
- 紺のトップバー・サイドメニュー（選択中は青）、白い作業面、青の見出し・タブ、淡い青灰の背景に変更した。ダイアログの見出しも紺。
- 異常値（ピンク）・変更項目（黄）・未保存の保存ボタン（赤）・緊急（赤）・入力ありのメニュー（黄）など、意味を持つ色は変えていない。
- 実装：`styles.css` の `:root`（色の変数）と末尾の「配色：臨床システム（電子カルテ）風」。

### ボタンの削除
- PCI（基本）：「連携パス印刷（DES）」「連携パス印刷（BMS）」「連携パス印刷（DCB）」を削除。
- カンファレンス（基本・血行動態・危険因子）：「検査未実施」（未入力の検査を一括で未実施にする）と「病歴総括からコピー」を削除。各検査タブの「検査未実施」チェックと、病歴総括の一覧（入院日のクリックで患者情報入力へ移動）は残す。
- 追加した文言の英語・中国語は `i18n/en.json`・`zh-CN.json` に追加。デモ HTML（`demo/cath-report-demo.html`）も作り直した（画面イメージ集 PDF は未更新）。

## 選択値マスタ（2026/11/24）

> **選択値マスタ＋監査機能の統合版（2026/11/24）**：監査機能の版（after-high9_audit）に選択値マスタを統合しました。選択値マスタの保存は監査ログに「選択値マスタの更新」として残り、行の ▶ で選択値ごとの「表示名・使用・並び順」の変更前→変更後を確認できます。

画面の選択肢（アプローチ部位・シース・造影剤・カテーテル形状・デバイス種別・薬剤の用法 など）を DB で管理し、管理者が画面から編集できるようにしました。

- **画面**：上部の「選択値」（管理者のみ）。左でカテゴリを選び、右で表示名の変更・並べ替え（▲▼）・追加・使用停止を行い、カテゴリ単位で保存します。
- **対象**：40 カテゴリ・243 選択値。施設で編集できるもの 26、標準の分類 14（TIMI・ACC/AHA Type・屈曲・蛇行・PCI 結果・NYHA・CCS・CAD-RADS・J-PCI の診断/症状 など。自動判定・レジストリで値を使うため編集不可 🔒）。
  ＋/−/不明 のような汎用の選択肢と、表の列・チェック項目（データ構造そのもの）はプログラムのままです。
- **既存データ**：レポートに保存するのは「コード」で、既存の値をそのままコードにしたため**移行は不要**です。保存済みのコードは削除・変更できず、使わなくなった値は「使用停止」にします。使用停止の値は新しい入力の候補から外れ、その値が入ったレポートでは「（使用停止）」付きで表示されます。
- **保存先**：Local Storage（`cath.optionMasters`）／ Node.js＋MongoDB（コレクション `option_categories`、選択値は配列で埋め込み。変更前の内容は `option_category_history`、要約は監査ログ `UPDATE_OPTIONS`）。
  初期データは起動時に、無いカテゴリだけ追加します（施設で編集した内容は上書きしません）。
- **同時更新**：version で検知（他の人が先に保存していれば 409）。
- 実装：
  - 定義（初期値）：`frontend/src/constants/options.ts` の `cat(...)`。選択肢を追加する時はここに書き、`npx tsx tools/gen_option_masters.ts` で初期データ（`sample-data/option-masters.json`）を作り直す。
  - 画面：`model/optionMaster.ts`（合成・表示する選択肢の決定・入力チェック）、`form/OptionsContext.tsx`（`SelectF`・`RadioF`・`TextF` の list が自動でマスタを使う）、`components/dialogs/OptionMasterDialog.tsx`。
  - サーバー：`backend-node/src/options.ts`（入力チェック・変更の要約）、`routes/api.ts`（`/api/options`）、`db.ts`（`seedOptionMasters`）。
  - テスト：`frontend/test/optionMaster.test.ts`、`backend-node/test/options.test.ts`。
  - デモ HTML（`demo/cath-report-demo.html`）も作り直し、選択値画面を Local Storage で操作できます。

## 多言語対応：日本語・English・中文（簡体字）（2026/11/26）

ヘッダー右上（ログイン画面は右上）の言語の切替で、画面の全文言（メニュー・ボタン・項目名・タブ・メッセージ・確定前の確認・検査報告書）を日本語・英語・簡体字中国語に切り替えます。TIMI・FFR などの英語の医学用語、人名・医療機関名はそのままです。

- **仕組み**：画面の文言は日本語のまま書き、表示の直前に DOM の文字（テキスト・title・placeholder・aria-label）を辞書で置き換えます（`frontend/src/i18n/translator.ts`）。React の再描画は MutationObserver で追いかけます。`confirm` / `alert` の文言も訳します。日本語に戻すと元の文字に戻します。
- **保存する値は変わりません**：入力欄の値・選択肢の value（コード）・ステータス（入力中／確定）などは日本語のまま保存されます。翻訳しない部分は `data-no-i18n` を付けます。
- **辞書**：`frontend/src/i18n/en.json`・`zh-CN.json`（同じ見出し：完全一致 約1,290 件＋パターン 約135 件。一覧は `docs/i18n/翻訳対照表.csv`。`{}` は数値・名前などの可変部分）。React 版・Node.js 版のソースから日本語の文字列を抜き出し、**日本語 → 英語、英語 → 中国語** の順に訳しました（中国語は英語の訳語を基準にそろえる）。足りない文言は両方の辞書に追加します（`test/i18n.test.ts` で見出しの一致と `{}` の数を検査）。
- **並べた語句**：「HT、喫煙（過去）、家族歴」のような並びは語句ごとに訳します（英語では区切りを「, 」「 / 」にする）。
- **英語の項目名**：日本語より長いため、文字を少し小さくし、幅に収まらなければ 2 行で表示します。
- **言語の保存**：Local Storage の `cath.lang`（`ja` / `en` / `zh-CN`）。
- **選択値マスタの英語・中国語の表示名**：選択値ごとに `labels: { "en": "…", "zh-CN": "…" }` を持てます。管理者は「選択値」ダイアログの「表示名（英語）」「表示名（中国語）」で編集できます（空なら日本語の表示名を辞書で訳して表示）。初期値は辞書から作成（`tools/gen_option_masters.ts` → `sample-data/option-masters.json`）。変更は監査ログに `コード.表示名(en)` などとして残ります。Node.js 版の API も `items[].labels` を受け付けて検査します（対応言語は en・zh-CN・200 文字以内）。
- **制限**：自由入力欄に保存済みの日本語の値（例：造影剤名の入力値）、CSV 出力の見出し・内容、サンプルデータの名称は日本語のままです。

## 起動方法

### 1. フロントエンドのみ（Local Storage・既定）
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```
初回起動時にサンプルデータが Local Storage に投入されます。バックエンド不要で全機能を試せます。

### 2. MongoDB + バックエンド（Remote DB）
```bash
docker compose up -d mongo            # MongoDB を起動
cd backend-node && npm install && npm run dev        # http://localhost:8080/api
```

DB が空なら起動時にサンプルデータを投入します（`SEED_ON_STARTUP=false` で無効化）。
画面右上の「💾 Local」ボタン →「Remote DB」を選択すると切り替わります（API URL 既定 `/api`。開発サーバーが 8080 へプロキシ）。

環境変数: `PORT` / `MONGODB_URI` / `MONGODB_DB`(Node) / `CORS_ORIGIN` / `SEED_ON_STARTUP` / `SAMPLE_DIR`(Node)

## 主な仕様

| 要件 | 実装 |
|---|---|
| 入力 UI のタイトルは右寄せ | `form/fields.tsx` の `Fld`（ラベル幅指定＋右寄せ） |
| 変更時「保存」ボタンが赤 | `isDirty`（保存値と編集値の比較）で `btn-dirty`（赤・点滅） |
| 画面遷移時に変更確認 | `guard()` が全遷移（メニュー・レコード送り・カテ履歴・一覧・保存先切替）を仲介 |
| 「取消」 | 編集内容を破棄して遷移 |
| 「キャンセル」 | 遷移せず、保存値から変更された項目を黄色表示 |
| 永続化切替 | `storage/` の `StorageAdapter`（LocalStorage / Remote REST）。既定 Local |
| 画面間のデータ関連 | 共有項目は同一パスを参照（docs/ER.md 参照）。例：J-PCI の透視時間＝カテ記録の透視時間 |
| コンポーネント化 | 入力部品（`TextF/NumF/RadioF/CheckF/TripleF…`）はパス指定だけで値・変更判定・黄色表示が働く |

### 画面と入力ロジック
- **カテ記録**：目的（CAG/PCI/S-G/EVT/Follow-up/その他1/その他2）、Follow-up→理由、担癌患者→癌の名称、大動脈疾患→分類が入力可能に。シース（名称・サイズ）、造影剤（種類・使用量）、術者/助手 各3名、Hemodynamics の RA〜Ao pre は収縮期/拡張期/平均、HBs抗原・HCV抗体（検査日・定性・C値）、検査値は基準範囲外をピンク表示、前回からコピー。
- **CAG/LVG**：Approach（Artery・シース名称/サイズ・Vein・シース名称/サイズ・サポート）、Catheter 10 項目（形状・サイズ、任意1/2は名称入力）、セグメント所見表（Normal 一括・75%以上ピンク）、Collaterals / Bypass Grafts を「送達元 → 送達先」の2入力＋矢印で表現、病変枝数を所見から算出、過去所見/コメントのコピー。LVG は推測項目（容積・EF 算出、AHA 7分画の壁運動図をクリックで入力、MR、AOG）。
- **PCI**：基本・病変形態・Device・Bif/CTO・Complication・J-PCI・出血/血栓リスク（HBR 判定・CREDO-Kyoto スコア自動計算）・AMI（Onset/Door to balloon 自動計算、時間経過シート）・検索用・参考資料（分岐部タイプ/ストラテジー/Medina の模式図）。病変形態の「取得」は Pressure Wire の QCA を取り込み。
- **Pressure/IVUS**：Pressure Wire の病変 1〜5 列（可変。FFR≦0.80 等をピンク表示）、Lesion 1〜5 タブ（Pressure Wire の病変と同じ数・同じ病変名で連動。Pre/Post × 病変部位/Proximal/Distal、プラーク CSA・面積率・偏心率を算出）。
- **PCPS / MACE**：時間差・PCI 後経過日数を自動計算。MACE タブは可変（最大 5）。
- **カンファレンス**：血行動態・危険因子・LVG 値・予後はカテ記録/LVG と共通データ。各検査タブの「検査未実施」、Previous PCI は当院 PCI 歴を自動表示。
- **画像**：画像アップロード（1.5MB まで）、種別・撮影方向・対象病変・所見・キー画像、拡大表示。サンプルにシネ/心電図/IVUS/X-P の模式画像を同梱。

## 補足
- 画面の外部連携ボタン（数値取得・採血取得 等）はダミーです（通知を表示）。ヘッダーの G-NAVI・WEB・予定表・病歴総括 ボタンは 2026/11/26 に削除しました。
- Local Storage は約 5MB が上限のため、画像を多く扱う場合は Remote DB を使用してください。
- サンプルデータの患者・医師名はすべて架空です。

## レビュー用デモ（HTML 単一ファイル）・画面イメージ
- `demo/cath-report-demo.html` … ダブルクリックでブラウザ表示（サーバー・インストール不要、Local Storage 保存、サンプルデータ入り）。
  React 互換の簡易ランタイム（`tools/demo/mini-react.js`）で同じソースを動かしています。再生成: `node tools/demo/build-demo.mjs`
- `demo/screenshots/*.png` … 全画面の画像（ログイン画面を含む 49 枚）。再生成: `python3 tools/demo/screenshots.py`（Playwright + Chrome）
- `demo/cath-report-screenshots.pdf` … 全画面イメージ集（A3・表紙/目次付き）。再生成: `python3 tools/demo/screenshots_pdf.py`
- `docs/field_list.xlsx` … 全入力項目一覧（Excel：画面別集計／項目一覧 1,040 行／選択肢一覧）。再生成: `python3 tools/gen_field_list.py`（事前に defaults を JS へ変換した /tmp/dump.json が必要。手順はスクリプト冒頭参照）
- `docs/er_a3/` … A3 印刷用に分割した ER 図（全体概要＋グループ別 6 ページ、PNG 200dpi / SVG / 全ページ PDF）。再生成: `python3 tools/gen_er_a3.py`
- `sample-data/images/` … サンプル画像（38枚・SVG、架空の模式図）と一覧 index.csv。サンプルデータ（reports.json）に埋め込み済み。生成: `tools/sample_images.py`
  ※既にブラウザで一度デモを開いている場合は、画面右上「💾 Local」→「現在の保存先にサンプルデータを投入」で新しいサンプルに入れ替わります。
- `docs/architecture/` … システム構成図・データフロー図（DFD）・画面間データ連携図・処理シーケンス図（SVG / PNG / A3 PNG / `architecture_a3.pdf`）。再生成: `python3 tools/gen_arch_diagrams.py`
- `docs/datamodel/datamodel_dataflow.pdf` … **統合版（選択値マスタ＋監査機能）のデータモデル・データフロー**（A3 横 13 ページ：概念 ER、MongoDB・Local Storage のモデル、レポートの構造、選択値・監査のデータ、DFD、保存・選択値変更・ログインのシーケンス、CRUD 表）。再生成: `python3 tools/docs/datamodel/build.py`（Graphviz・mermaid-cli・Chrome）
- `docs/operations/operations_manual.pdf` … **運用手順書（統合版）**（A4 19 ページ：導入、日常の確認、利用者・マスタ・選択値の管理、監査ログの点検、バックアップと復元、更新、障害対応、セキュリティの点検）
