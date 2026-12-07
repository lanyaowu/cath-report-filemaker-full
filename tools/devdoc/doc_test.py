"""テストケース説明書 A4 縦"""
from common import build, cover, dot_svg, fig, table, F

# (ID, テスト名, 目的, 方法（入力・操作）, 確認内容（期待結果）)
FE = {
 'model.test.ts': ('データモデルの基本操作', 'パス操作・既定値・読込時の整形・変更検出・主画面・権限表', [
  ('FE-MOD-01', 'パス操作：getAt・setAt はイミュータブル', '画面の値の更新で元のデータを壊さないこと（変更判定の前提）', '入れ子のオブジェクトに <code>setAt(a, "x.y.1.z", "b")</code>', '新しい値が読める／元の a は変わらない／変えていない部分は同じ参照／無いパスは undefined'),
  ('FE-MOD-02', 'mergeDefaults：欠けた項目を既定値で補い、既存の値と未知の項目は残す', '古いデータを読んでも全項目がそろうこと', '既定値と、一部だけ値を持つデータ（未知の項目・配列を含む）を合成', '欠けた項目は既定値、既存の値と未知の項目はそのまま、配列は既定の長さまで補う'),
  ('FE-MOD-03', 'normalizeReport：旧データ（項目不足）を補完し、version などサーバーの項目は残す', 'DB の移行なしで旧データを開けること', 'id・patientRef・施行日・version だけのレポートを整形', '施行日は残る／カテ記録の項目が新規と同じ構成になる／version=3 が残る'),
  ('FE-MOD-04', '画面クリア：各セクションの既定値は空', '「入力内容のクリア」で値が残らないこと', '<code>SECTION_FACTORIES</code> の全セクションの既定値を作る', 'どのセクションにも値が無い（<code>hasAnyValue</code> が false）'),
  ('FE-MOD-05', 'deepEqual（変更の検出）', '未保存の変更（isDirty）を正しく判定すること', '新規レポートとその JSON 複製、1 項目だけ変えたもの', '複製は等しい／1 項目でも違えば等しくない'),
  ('FE-MOD-06', '主画面：危険因子はカテ記録が主', '共有項目の参照表示の判定（OWNERSHIP）', '<code>ownerOf("report.cathRecord.risk.DM")</code> と似た名前の別パス', '危険因子は定義あり／前方一致でない似た名前（cineNoXX）は null'),
  ('FE-MOD-07', '権限表（サーバーと同じ）', '画面のボタン制御がサーバーと一致すること', '<code>hasPermission</code> に役割と権限を与える', '閲覧は編集不可、秘書は編集可・確定不可、医師は照合可・投入不可、未ログインは閲覧も不可'),
 ]),
 'calc.test.ts': ('臨床計算', 'BSA・BMI・LVG 指標・HBR・CREDO-Kyoto・IVUS・日付', [
  ('FE-CAL-01', 'BSA（DuBois）・BMI', '体格の計算値が正しいこと', '身長 170cm・体重 65kg、空や数値でない値', 'BSA 1.75・BMI 22.5／入力不足は空文字'),
  ('FE-CAL-02', 'LVG：SV・EF・各 Index', '左室造影の算出値が正しいこと', 'EDV 120・ESV 50・BSA 1.6・HR 70', 'SV 70・EF 58.3・CO 4.9・EDVI 75・ESVI 31.3・SVI 43.8・CI 3.06／EDV が空なら何も返さない'),
  ('FE-CAL-03', 'J-HBR：主要 1 つ以上 または 副次 2 つ以上', '出血リスク判定の基準', '主要・副次の該当の組み合わせ', 'なし→空、主要 1→HBR、副次 1→non-HBR、副次 2→HBR'),
  ('FE-CAL-04', 'CREDO-Kyoto：点数とリスク区分', '点数の合計と区分の境目', '配点 1・2・2 の項目を 1〜3 個選ぶ', '1 点 低リスク／3 点 中リスク／5 点 高リスク'),
  ('FE-CAL-05', 'IVUS 派生値・基準値外', 'IVUS の算出と異常値表示', '血管 CSA 10・内腔 4・最大厚 1.0・最小厚 0.2、基準 10〜40 の値', 'プラーク CSA 6・面積率 60・偏心率 0.8／42 は基準外、空と 25 は基準内'),
  ('FE-CAL-06', '日付：年齢・日数差・時間差', '年齢・経過日数・D2B などの計算', '誕生日の前後の施行日、11/1→11/20、10:00→11:30', '74 歳と 73 歳（誕生日前日）／19 日／90 分'),
 ]),
 'clinical.test.ts': ('臨床の判定', 'JCS 区分・手技時間・J-CTO・閉塞期間・ACC/AHA・病変成功・旧データの移行・確定前の確認', [
  ('FE-CLN-01', '狭窄度：AHA 分類 → JCS 区分（区間の上限で対応付け）', '報告書の狭窄度の区分が学会の区分に合うこと', 'AHA の Normal〜100、QCA の % を与える', 'Normal→0%、25→1-24%、75→50-69%、99→90-99% など／QCA 72% があれば 70-89% を優先／範囲外・文字は空'),
  ('FE-CLN-02', '手技時間：日付をまたぐ場合を含む', '夜間の手技も正しく計算すること', '09:10→10:25、23:30→00:40、片方が空・不正', '75 分、70 分／入力不足・不正は null'),
  ('FE-CLN-03', 'J-CTO：CTO 以外・未回答は null、5 項目回答で合計', 'スコアを途中の回答で出さないこと', 'CTO でない病変、4 項目だけ回答、5 項目回答', 'null／null／3 点（すべて no なら 0 点）'),
  ('FE-CLN-04', '閉塞期間：旧 Age of Occlusion から推定', '旧項目からの移行', '「&lt;1ヶ月」「1-3ヶ月」「&gt;3ヶ月」「不明」', '&lt;3m／&lt;3m／&gt;=3m／unknown'),
  ('FE-CLN-05', 'ACC/AHA：特徴から A/B1/B2/C を提案', 'Type の自動提案の規則', '病変長・石灰化・屈曲・蛇行・CTO と閉塞期間などを組み合わせた 12 通り', '判断材料なし→null、短い病変→A、B 特徴 1 つ→B1、2 つ以上→B2、20mm 超・90° 超・高度蛇行・3 か月以上の CTO→C'),
  ('FE-CLN-06', '病変成功：術後 ≤25% かつ TIMI 3', '成否の自動判定と QCA の優先', '術後 0・25・30%、TIMI 2・3、QCA 40% と目視 0% の矛盾', '0%/TIMI3・25%/TIMI3 は Success、30% や TIMI2 は Failure、QCA を優先して Failure'),
  ('FE-CLN-07', '旧データの移行：J-PCI の既往歴 → カテ記録、Age of Occlusion → 閉塞期間', '項目の移動後も旧データを正しく読めること', 'J-PCI 側だけに既往歴があるデータ、カテ記録にも値があるデータ', 'カテ記録へ移り J-PCI 側から消える／閉塞期間が埋まる／カテ記録の既存値は上書きしない'),
  ('FE-CLN-08', '確定時の警告：空のレポートは主要項目を列挙、入力すると消える', '確定前の確認が不足を漏れなく示すこと', '空のレポート → 項目を順に入力 → CAG → PCI の病変を追加', '必須項目が並ぶ／CAG をしていなければ CAG の項目は出ない／入力すると消える／成否が自動判定と違えば食い違いとして出る'),
 ]),
 'lists.test.ts': ('繰り返し項目', '新規の件数・最大数・可変長への整形・旧データ（固定枠）の移行', [
  ('FE-LST-01', '繰り返し項目：新規レポートは各 1 件から始まる', '新規作成の初期状態', '<code>createEmptyReport</code>', '側副血行・グラフト・ガイディング・マイクロ・GW・病変・Pressure・Device・MACE がすべて 1 件'),
  ('FE-LST-02', '繰り返し項目：最大数', '上限の値が仕様どおりであること', '<code>LIST_MAX</code>', '5・4・5・4・5・5・5・10・5'),
  ('FE-LST-03', 'fitList：末尾の空は除き、途中の空は残す（最低 1 件）', '番号（病変 1・2…）を変えずに整えること', '途中・末尾に空を含む配列、空配列、undefined', '末尾の空だけ除く／空なら 1 件／各要素は既定値で補う'),
  ('FE-LST-04', 'fitList：最大数を超えた入力済みの旧データは消さない', 'データを失わないこと', 'GW が 6 本入った 10 枠の旧データ', '6 本が残る（上限 5 を超えても削らない）'),
  ('FE-LST-05', 'normalizeReport：旧形式（固定数の配列）を可変長に整え、各要素を既定値で補う', '固定枠時代のデータを読めること', '側副血行 5 枠・GW 10 枠・病変 5 枠・Pressure 3 列の旧データ', '入力のある所まで残り、部分的な要素も全項目を持つ'),
  ('FE-LST-06', 'Pressure Wire と IVUS Lesion：数をそろえ、病変名は Pressure Wire 側に一本化', '同じ番号 N が同じ病変を指す前提を守ること', 'IVUS だけの旧データ、両方に食い違いのあるデータ', '数がそろう／食い違いは Pressure Wire 優先／Pressure が空なら IVUS の部位を移す'),
  ('FE-LST-07', 'PCI の Device：旧データ（Device1〜10 の固定枠）を可変長に整える', 'Device の番号を変えないこと', '途中が空の 10 枠と、全部空の 10 枠', '途中の空は残し末尾を除いて 3 件／全部空は 1 件'),
  ('FE-LST-08', 'MACE：旧データ（MACE 1〜5 の固定タブ）を可変長に整える', 'MACE タブの移行', '途中が空の 5 タブ、MACE が無いデータ、全部空', '3 タブ（欠けた項目は補う）／1 タブ／1 タブ'),
 ]),
 'audit.test.ts': ('監査ログ（画面側）', '差分の抽出・除外項目・項目名・確定解除の印・CSV', [
  ('FE-AUD-01', '監査ログ：変わった項目だけを取り出す（配列は番号、変更前・変更後つき）', '「何を変えたか」を正確に記録すること', 'レポートの Cine No と病変 1 の Target を変える', '変わった 2 項目だけが、パス・前・後つきで出る'),
  ('FE-AUD-02', '監査ログ：version・更新日時・登録履歴・画像本体は記録しない。false と空は同じ', 'ログの肥大と無意味な差分を防ぐこと', 'version・updatedAt・history・dataUrl・false/undefined/null を変える', '画像のファイル名の変更だけが残る／true→false は記録'),
  ('FE-AUD-03', '監査ログ：新規は空でない項目、削除された配列の要素も記録。長い値は 200 文字で切る', '新規・削除・長文の扱い', '新規の文書、配列の要素の削除、300 文字の値', '空でない項目だけ／削除された要素も記録／200 文字＋省略記号'),
  ('FE-AUD-04', '監査ログ：項目名の表示', '画面で読める見出しにすること', 'パス（病変・Pressure・氏名・GW・MACE・未知の項目）', '「PCI › 病変1 › Target」などの日本語の見出し／未知はそのまま'),
  ('FE-AUD-05', '監査ログ：確定解除と、次の確定までの変更に印を付ける', '確定後の修正を追えること', '確定 → 確定解除 → 変更 → 再確定 → 変更 の 5 件', 'confirm・unlock・afterUnlock・confirm・印なし'),
  ('FE-AUD-06', '監査ログ：CSV は BOM 付き、変更は 1 項目 1 行', 'Excel で開ける CSV', '変更 2 項目のログと変更なしのログ', '先頭に BOM／見出し＋3 行／「"」は二重にして囲む'),
 ]),
 'optionMaster.test.ts': ('選択値マスタ（画面側）', 'カテゴリ数・初期値・候補の作り方・合成・入力チェック・監査用の要約', [
  ('FE-OPT-01', '選択値マスタ：40 カテゴリ（編集可 26・標準の分類 14）、コードの重複なし', '定義の数と一意性', '<code>OPTION_CATEGORY_DEFS</code>', '40 件、編集可 26、コードと各選択値に重複なし'),
  ('FE-OPT-02', '選択値マスタ：配列からカテゴリを引ける（マスタ管理外は undefined）', '画面の部品がどのカテゴリかを判定できること', 'APPROACHES・TIMI・PM_OPTS・任意の配列', 'APPROACH／TIMI／管理外は undefined'),
  ('FE-OPT-03', '選択値マスタ：初期値は現在の値をそのままコードにする（既存レポートの移行が不要）', '導入時に既存データを変えずに済むこと', 'APPROACH の初期値', 'コード＝表示名＝従来の値、すべて使用中、version 0'),
  ('FE-OPT-04', '選択値マスタ：初期データ（sample-data/option-masters.json）がプログラムの定義と一致する', 'サーバーの初期投入と画面の定義のずれを防ぐこと', 'frontend/src/data/option-masters.json（sample-data と同じ内容）と <code>defaultOptionCategories()</code> を比較', '完全に一致'),
  ('FE-OPT-05', 'resolveOptions：使用停止は候補から外し、並び順に従う', '候補の作り方', 'Rt Radial を使用停止、Lt Radial を先頭に', 'Lt Radial が先頭、Rt Radial は出ない'),
  ('FE-OPT-06', 'resolveOptions：保存済みの値は使用停止・マスタに無くても表示する', '過去のレポートの値を消さないこと', '使用停止の値・マスタに無い値・空を保存済みとして渡す', '「（使用停止）」付きで末尾に表示／無い値もそのまま表示／空は足さない'),
  ('FE-OPT-07', 'resolveOptions：表示名を変えてもコード（保存される値）は変わらない', 'コードで保存する考え方', '造影剤の表示名を変更', 'value は元のコード、label だけ変わる'),
  ('FE-OPT-08', 'resolveOptions：マスタが無ければプログラムの定義のまま', 'マスタ未対応・取得失敗時の動き', 'カテゴリ undefined', '定義の配列をそのまま候補にする'),
  ('FE-OPT-09', 'mergeWithDefaults：保存済みを使い、新しいカテゴリは初期値、標準の分類は常にプログラムの定義', '保存済みとプログラムの合成規則', '編集した APPROACH、改変された TIMI、廃止カテゴリを含む保存済み', 'APPROACH は保存済み、TIMI は定義に戻る（version は保持）、未保存は初期値、廃止は除く、null でも 40 件'),
  ('FE-OPT-10', 'validateCategory：コード・表示名の必須、重複、標準の分類、使用中 0 件', '画面での入力チェック', '重複・表示名空・コード空、標準の分類、全部使用停止', 'それぞれのエラー文言が出る'),
  ('FE-OPT-11', 'normalizeCategory：空白を除き、並び順を振り直す', '保存前の整形', '前後に空白のあるコード・表示名、乱れた並び順', '空白を除き 10・20 と振り直す'),
  ('FE-OPT-12', '監査ログ用：変更の要約と項目ごとの変更（サーバーと同じ形）', 'サーバーと同じ形でログに残すこと', '並べ替え・使用停止・追加を含む変更', '要約「使用停止:IABP 追加:ECMO 並べ替え」と項目ごとの変更 5 件'),
 ]),
 'i18n.test.ts': ('多言語表示', '辞書の整合・英語/中国語の翻訳・パターン・選択値の言語別表示名', [
  ('FE-I18-01', '辞書：完全一致とパターン（{} の数が訳と同じ・英語と中国語で同じ見出し）', '辞書の抜け・崩れを防ぐこと', 'en.json と zh-CN.json の全件', '各 1,000 件超／訳が空でない／可変部分 {} の数が一致／英中で見出しが同じ'),
  ('FE-I18-02', '翻訳：英語（並べた語句の区切りは英語の形に）', '英語表示の正しさ', '画面の文言・可変部分つきの文・「・」「、」区切り', '「Log out」「Male / 74 y」「HT, Smoking (former), …」など／言語の切替で辞書が変わる'),
  ('FE-I18-03', '翻訳：日本語のままなら何もしない・中文で完全一致・前後の空白を残す', '翻訳の基本動作', '最小限の document を渡して中国語で開始', '日本語は変えない／完全一致で訳す／空白を保つ／医学用語・人名は変えない'),
  ('FE-I18-04', '翻訳：パターン（可変部分・可変部分の中の訳・改行ごと）', '可変の文言の翻訳', '件数・人名・年齢を含む文、改行、記号で始まる文、並べた語句', '可変部分を残して訳す／短いパターンは数値だけ／改行ごとに訳す／html の lang が zh-CN'),
  ('FE-I18-05', '選択値マスタ：言語ごとの表示名（無ければ日本語の表示名。値はコードのまま）', '選択肢の多言語表示', '中国語名を持つ・持たない・使用停止の選択値', '中国語名があれば使い、無ければ日本語／使用停止は「（已停用）」／value はコード'),
  ('FE-I18-06', '選択値マスタ：中国語の表示名の整形・入力チェック・監査ログ', '言語別表示名の保存規則', '空白付き・空・201 文字・未対応言語（fr）', '空白を除く／空は持たない／200 文字超と未対応言語はエラー／変更をログの形で出す'),
  ('FE-I18-07', '選択値マスタ：初期値の中国語の表示名は画面の辞書から', '初期値に訳を付けること', '<code>defaultOptionCategories()</code>', '造影剤に英中の表示名／英語の値には付けない／20 件超に付く'),
 ]),
}

BE = {
 'security.test.ts': ('認証の中核', 'パスワード・トークン・権限・ログイン失敗の制限', [
  ('BE-SEC-01', 'パスワード：正しいものだけ一致する', '照合の正しさ', '<code>hashPassword("secret-1", 1000)</code> と照合', '形式 pbkdf2_sha256$1000$…／正しいものだけ true／平文の保存値は false'),
  ('BE-SEC-02', 'パスワード：Spring 版と同じ形式（既知のハッシュを検証できる）', 'ハッシュ作成ツールとの互換', 'salt を固定してハッシュを作る', '決まった形式になり照合できる'),
  ('BE-SEC-03', 'トークン：署名・期限・改ざんを検査する', 'なりすまし・期限切れを防ぐこと', '時刻を固定して発行し、鍵違い・期限後・中身の書き換え・形式不正で検証', '正しいものだけ利用者を返し、他はすべて null／期限は発行＋60 分'),
  ('BE-SEC-04', '権限：役割ごとの可否', '役割×権限の表', '<code>can(役割, 権限)</code>', '閲覧は読むだけ、秘書は確定不可、医師はマスタ不可、管理者は投入可、未ログインは不可'),
  ('BE-SEC-05', 'ログイン失敗：5 回でロックし、期限後に解除', '総当たり攻撃の防止', '同じ ID で 4 回・5 回失敗、15 分後、成功', '4 回はロックなし／5 回で 15 分ロック／期限後と成功で解除'),
 ]),
 'rules.test.ts': ('レポート保存の業務ルール', '比較・権限・確定ロック・登録履歴・記録者・version', [
  ('BE-RUL-01', 'jsonEqual：キーの順序と undefined を無視', '確定ロックの比較の正しさ', '順序違い・undefined・型違い・配列の順序違い', '順序と undefined は同じとみなす／型・配列の順序は違う'),
  ('BE-RUL-02', '権限：閲覧者は保存できない／秘書は確定・照合できない', 'サーバーでの権限の強制', '閲覧・秘書・医師でそれぞれ保存・確定・照合', '閲覧の保存 403／秘書の確定・照合 403（新規で確定も）／秘書の入力と医師の確定・照合は OK'),
  ('BE-RUL-03', '確定ロック：確定済みは内容を変更できない（ステータス・照合・登録者・履歴は可）', '確定後の改ざん防止', '確定済みのまま内容・照合・登録者・履歴・version を変える、確定解除と同時に変える', '内容の変更は 409／照合・登録者・履歴などは OK／確定解除と同時なら OK'),
  ('BE-RUL-04', '登録履歴：既存の履歴は変更・削除できない', '記録の改ざん防止', '履歴を空にする、記録者を書き換える', 'どちらも 409'),
  ('BE-RUL-05', 'stampHistory：追加分の記録者をログイン利用者にする／追加がなければ 1 件追加', '記録者の詐称を防ぐこと', '「自己申告」の記録者で 1 件追加、追加なしで保存', '記録者がログイン利用者に置き換わる／追加なしは「保存」を 1 件追加'),
  ('BE-RUL-06', 'checkVersion：新規は 0、更新は一致すれば +1、不一致・未指定は 409', '同時更新（上書き事故）の検知', '新規、一致、version の無い既存データ、不一致、未指定', '0／+1／0 とみなして 1／409「他の端末」／409「version が必要」'),
 ]),
 'options.test.ts': ('選択値マスタ（サーバー側）', '保存時の入力チェック・同時更新・初期データ・監査用の変更・言語別表示名', [
  ('BE-OPT-01', '選択値マスタ：追加・表示名の変更・使用停止・並べ替えができ、並び順を振り直す', '正常な編集が保存できること', '既存 2 件に表示名変更・使用停止・追加・並べ替え', '整形された 3 件（並び順 10・20・30）と要約の文'),
  ('BE-OPT-02', '選択値マスタ：保存済みのコードは削除できない・重複・必須・標準の分類は 400', '不正な保存を拒むこと', '既存の削除・重複・表示名空・コード空・全部停止・標準の分類・items なし', 'すべて 400 と理由の文言'),
  ('BE-OPT-03', '選択値マスタ：version が違えば 409（同時更新）', '同時編集の検知', '一致・不一致の version', '一致は +1／不一致は 409'),
  ('BE-OPT-04', '選択値マスタ：初期データは 40 カテゴリ・コードの重複なし', '初期投入データの正しさ', 'sample-data/option-masters.json を読む', '40 件、カテゴリと選択値のコードに重複なし'),
  ('BE-OPT-05', '選択値マスタ：監査ログの項目ごとの変更（表示名・使用・並び順。コードの「.」は「．」）', 'ログのパスが壊れないこと', '「JL3.5」のように「.」を含むコードの変更', '項目ごとの変更 6 件、「.」は全角「．」に置換／変更なしは 0 件'),
  ('BE-OPT-06', '選択値マスタ：言語ごとの表示名（en・zh-CN。空は持たない・他の言語は不可・監査ログに残す）', '言語別表示名の保存規則（画面と同じ）', '空白付き・空・fr・形式不正・201 文字', '整形して保存／空は持たない／不正はエラー／変更を要約とログに残す'),
  ('BE-OPT-07', '選択値マスタ：英語の表示名も持てる', '英語の表示名', 'en と zh-CN の両方を付ける', '両方を保存し、要約に両方が出る'),
 ]),
}

ORDER_FE = ['model.test.ts', 'calc.test.ts', 'clinical.test.ts', 'lists.test.ts', 'audit.test.ts', 'optionMaster.test.ts', 'i18n.test.ts']
ORDER_BE = ['security.test.ts', 'rules.test.ts', 'options.test.ts']
n_fe = sum(len(FE[k][2]) for k in FE)
n_be = sum(len(BE[k][2]) for k in BE)
assert n_fe == 54 and n_be == 18, (n_fe, n_be)

TGT = {
 'model.test.ts': 'utils/path・model/defaults・model/ownership・auth/permissions',
 'calc.test.ts': 'utils/calc・utils/date', 'clinical.test.ts': 'utils/clinical・model/defaults',
 'lists.test.ts': 'model/defaults', 'audit.test.ts': 'audit/diff・audit/labels・audit/model',
 'optionMaster.test.ts': 'model/optionMaster・constants/options・data/option-masters.json',
 'i18n.test.ts': 'i18n/translator・en.json・zh-CN.json・model/optionMaster',
 'security.test.ts': 'security.ts', 'rules.test.ts': 'rules.ts', 'options.test.ts': 'options.ts・rules.ts・sample-data/option-masters.json',
}


def cases_table(rows):
    body = [[f'<span class="mono" style="font-size:7.6pt">{i}</span>', f'<b>{n}</b><br><span style="color:#4a5d66">目的：{p}</span>', m, e,
             '<span class="tag t-ok">合格</span>'] for i, n, p, m, e in rows]
    return table(['ID', 'テスト名・目的', '方法（入力・操作）', '確認内容（期待結果）', '結果'], body, ['nw', '', '', '', 'c'], ['17mm', '52mm', '44mm', None, '11mm'])


def section(prefix, num, files, data, kind):
    out = ''
    for j, f in enumerate(files, 1):
        title, scope, rows = data[f]
        out += f'''<h2 id="{prefix}-{j}">{num}.{j}　{title}（{f}・{len(rows)} 件）</h2>
<div class="kv"><b>テスト機能</b><span>{scope}</span><b>対象ソース</b><span class="mono" style="background:none">{kind}/src/{TGT[f].replace('・', ' ・ ')}</span></div>
{cases_table(rows)}'''
    return out


COV = dot_svg(f'''digraph G {{ graph [rankdir=LR, fontname="{F}", nodesep=0.12, ranksep=0.9, bgcolor="transparent"];
 node [shape=box, style="rounded,filled", fontname="{F}", fontsize=8.5, margin="0.08,0.03", height=0.3];
 edge [color="#8fa3ad", arrowsize=0.5];
 subgraph cluster_t {{ label=<<B>テスト</B>>; style="rounded"; color="#c5d1d6"; fontsize=10;
  node [fillcolor="#fff7e6", color="#d0a050"];
  t1 [label="model.test（7）"]; t2 [label="calc.test（6）"]; t3 [label="clinical.test（8）"]; t4 [label="lists.test（8）"]; t5 [label="audit.test（6）"];
  t6 [label="optionMaster.test（12）"]; t7 [label="i18n.test（7）"]; b1 [label="security.test（5）", fillcolor="#eaf6ec", color="#4c9a5a"]; b2 [label="rules.test（6）", fillcolor="#eaf6ec", color="#4c9a5a"]; b3 [label="options.test（7）", fillcolor="#eaf6ec", color="#4c9a5a"]; }}
 subgraph cluster_s {{ label=<<B>対象ソース</B>>; style="rounded"; color="#c5d1d6"; fontsize=10;
  node [fillcolor="#eef5fc", color="#8fb3da"];
  path [label="utils/path"]; def [label="model/defaults"]; own [label="model/ownership"]; perm [label="auth/permissions"]; calc [label="utils/calc"]; date [label="utils/date"];
  cln [label="utils/clinical"]; adiff [label="audit/diff"]; alab [label="audit/labels・model"]; om [label="model/optionMaster"]; cop [label="constants/options"]; tr [label="i18n/translator＋辞書"];
  sec [label="security.ts", fillcolor="#eaf6ec", color="#4c9a5a"]; rul [label="rules.ts", fillcolor="#eaf6ec", color="#4c9a5a"]; opt [label="options.ts", fillcolor="#eaf6ec", color="#4c9a5a"]; }}
 t1 -> path; t1 -> def; t1 -> own; t1 -> perm; t2 -> calc; t2 -> date; t3 -> cln; t3 -> def; t4 -> def; t5 -> adiff; t5 -> alab; t5 -> def;
 t6 -> om; t6 -> cop; t7 -> tr; t7 -> om; b1 -> sec; b2 -> rul; b2 -> sec; b3 -> opt; b3 -> rul; }}''')

B = []
B.append('''<h1 class="nobreak" id="c0" style="break-before:page">0　この文書について</h1>
<div class="kv"><b>目的</b><span>心カテーテルレポートシステムの自動テスト（FrontEnd 54 件・BackEnd 18 件、計 72 件）について、テストする機能・目的・方法・確認内容・実行結果を説明する。あわせて、テストしていない範囲と追加の提案を示す。</span>
<b>対象読者</b><span>保守を行う開発者、テストの追加・レビューを行う担当者、品質を確認する管理者</span>
<b>対象</b><span>frontend/test（7 ファイル）、backend-node/test（3 ファイル）。2026-12-02 時点</span>
<b>実行結果</b><span>2026-12-02 に実行し、<b>72 件すべて合格</b>（2.4 節）。ただし FrontEnd は現在の設定のままでは実行が始まらないため、一時的に設定を変えて実行した（2.3 節）</span>
<b>関連文書</b><span>ソースコード説明書（DEV-01）、システム設計仕様書</span>
<b>テスト ID</b><span>FE-（FrontEnd）／BE-（BackEnd）＋ 対象の略号 ＋ 番号。例 FE-CLN-06</span></div>''')

B.append(f'''<h1 id="c1" class="nobreak" style="margin-top:8mm">1　テストの方針</h1>
<h2 id="c1-1">1.1　種類と範囲</h2>
<p>現在の自動テストは<b>単体テスト</b>のみで、<b>画面やサーバーの API を動かさずに、業務の規則を担う関数を直接呼び出して</b>確かめる。対象は次の 2 つに絞られている。</p>
<ul><li><b>FrontEnd</b>：React に依存しない部分（計算・臨床の判定・データの整形・監査ログの差分・選択値マスタ・翻訳）。画面の表示・保存・確定前の確認・帳票が使う規則の土台。</li>
<li><b>BackEnd</b>：サーバーで強制する規則（パスワード・トークン・権限・確定ロック・登録履歴・同時更新・選択値の入力チェック）。DB や HTTP は使わない。</li></ul>
{table(['区分', 'ファイル', '件数', '主なテスト機能'], [
 ['FrontEnd', 'model.test.ts', '7', 'パス操作・既定値・整形・変更検出・主画面・権限表'],
 ['FrontEnd', 'calc.test.ts', '6', 'BSA・BMI・LVG・HBR・CREDO・IVUS・日付'],
 ['FrontEnd', 'clinical.test.ts', '8', 'JCS 区分・手技時間・J-CTO・ACC/AHA・病変成功・旧データ移行・確定前の確認'],
 ['FrontEnd', 'lists.test.ts', '8', '繰り返し項目の件数・最大数・可変長への整形'],
 ['FrontEnd', 'audit.test.ts', '6', '監査ログの差分・項目名・確定解除の印・CSV'],
 ['FrontEnd', 'optionMaster.test.ts', '12', '選択値マスタの定義・候補・合成・入力チェック'],
 ['FrontEnd', 'i18n.test.ts', '7', '辞書・英語/中国語の翻訳・言語別の表示名'],
 ['BackEnd', 'security.test.ts', '5', 'パスワード・トークン・権限・ログイン失敗の制限'],
 ['BackEnd', 'rules.test.ts', '6', '権限・確定ロック・登録履歴・記録者・version'],
 ['BackEnd', 'options.test.ts', '7', '選択値マスタの保存時チェック・同時更新・初期データ'],
 ['<b>合計</b>', '10 ファイル', '<b>72</b>', ''],
], ['', 'mono', 'n', ''], ['18mm', '38mm', '12mm', None])}
<h2 id="c1-2">1.2　テストと対象ソースの対応</h2>
{fig(COV, '図 1-1　テストファイル（左）と、テストが呼び出す対象ソース（右）。括弧内は件数', '160mm')}
<h2 id="c1-3">1.3　テストの書き方</h2>
<ul><li><b>仕組み</b>：Node.js 標準の <code>node:test</code> と <code>node:assert/strict</code>。追加のテスト用ライブラリは使わない。</li>
<li><b>テスト名</b>：日本語で、確かめる仕様を 1 文で書く（例「病変成功：術後 ≤25% かつ TIMI 3」）。1 つのテストで 1 つの仕様をまとめて確かめる。</li>
<li><b>入力の作り方</b>：本番と同じ既定値の関数（<code>createEmptyReport</code>・<code>createPciLesion</code> など）でデータを作り、必要な項目だけ変える。旧データは JSON を直接組み立てる。</li>
<li><b>期待値</b>：<code>assert.equal</code>・<code>deepEqual</code> で値を、エラーは <code>RuleError</code> の「状態コード＋文言」を正規表現（<code>/^409 確定済み/</code> など）で確かめる。</li>
<li><b>結果が変わらない工夫</b>：時刻（トークンの期限・ログイン失敗）、鍵、salt、反復回数を引数で固定する。DOM は最小限の偽の document を渡す。</li>
<li><b>サーバーと同じ規則</b>：画面とサーバーで同じ規則（権限表・選択値の入力チェック・監査用の要約）は、両方のテストで同じ例を確かめる。</li></ul>''')

B.append('''<h1 id="c2">2　実行方法と結果</h1>
<h2 id="c2-1">2.1　FrontEnd</h2>
<pre>cd frontend
npm install          # 初回のみ
npm test             # = tsc -p tsconfig.test.json（.test-build にビルド）
                     #   → .test-build/package.json を CommonJS に → node --test ".test-build/test/*.test.js"</pre>
<p>テスト用の tsconfig（<code>tsconfig.test.json</code>）は、テストと React に依存しないソース（utils・model・auth・types・state/screens・constants・i18n/translator）だけを CommonJS にビルドする。画面（.tsx）はビルドしない。</p>
<h2 id="c2-2">2.2　BackEnd</h2>
<pre>cd backend-node
npm install          # 初回のみ
npm test             # = node --experimental-strip-types --no-warnings --import ./test/register.mjs --test test/*.test.ts</pre>
<p>ビルドせず、Node.js の型の除去機能で .ts を直接実行する。<code>test/register.mjs</code> は、ソース中の <code>import './x.js'</code> を同名の <code>.ts</code> に読み替える。Node.js 22 以上が必要。MongoDB は不要。</p>
<h2 id="c2-3">2.3　現在の実行上の問題（FrontEnd）</h2>
<div class="warn"><b>現象</b>：導入済みの TypeScript 5.9.3 では、<code>npm test</code> の最初の <code>tsc -p tsconfig.test.json</code> が次のエラーで止まり、テストが 1 件も実行されない。<br>
<code>tsconfig.test.json(6,25): error TS5095: Option 'bundler' can only be used when 'module' is set to 'preserve' or to 'es2015' or later.</code><br>
<b>原因</b>：tsconfig.test.json が <code>module: "commonjs"</code> にしたまま、継承元の <code>moduleResolution: "bundler"</code> を使っている。package.json の指定は <code>^5.6.3</code> のため、5.9 系が入るとこの組み合わせが拒否される。</div>
<p><b>今回の実行での回避</b>：作業用の複製で、コマンドラインで <code>moduleResolution</code> を上書きしてビルドした（ソースは変えていない）。</p>
<pre>npx tsc -p tsconfig.test.json --moduleResolution node10
node -e "require('fs').writeFileSync('.test-build/package.json','{\\"type\\":\\"commonjs\\"}')"
node --test .test-build/test/*.test.js</pre>
<p><b>恒久対応の案</b>：tsconfig.test.json の compilerOptions に <code>"moduleResolution": "node10"</code>（または <code>"node"</code>）を加える。なお node10 は TypeScript の今後の版で廃止予定のため、将来はテストも ES モジュールで実行する形（BackEnd と同じく <code>--experimental-strip-types</code> など）への移行を検討する。</p>
<h2 id="c2-4">2.4　実行結果（2026-12-02）</h2>
<div style="break-inside:avoid">''' + table(['区分', '実行環境', '件数', '合格', '不合格', '所要時間'], [
    ['FrontEnd', 'Node.js 22.23.5・TypeScript 5.9.3（2.3 の回避で実行）', '54', '54', '0', '約 0.54 秒'],
    ['BackEnd', 'Node.js 22.23.5', '18', '18', '0', '約 0.57 秒'],
    ['<b>合計</b>', '', '<b>72</b>', '<b>72</b>', '<b>0</b>', ''],
], ['', '', 'n', 'n', 'n', 'n'], ['20mm', None, '14mm', '14mm', '14mm', '20mm']) + '''
<pre># tests 54 / # pass 54 / # fail 0 / # cancelled 0 / # skipped 0 / # todo 0     （FrontEnd）
# tests 18 / # pass 18 / # fail 0 / # cancelled 0 / # skipped 0 / # todo 0     （BackEnd）</pre></div>
<p>実行はお使いの PC の作業用の複製（node_modules は元のものを参照）で行い、元のフォルダには何も書き込んでいない。各テストケースの結果は 3・4 章の「結果」欄に示す。</p>
<h2 id="c2-5">2.5　結果の読み方と失敗したとき</h2>
<ul><li><code>ok N - テスト名</code> は合格、<code>not ok</code> は不合格。不合格の行の下に、期待値（expected）と実際の値（actual）、行番号が出る。</li>
<li>一部だけ実行するには <code>node --test --test-name-pattern="病変成功" …</code> のようにテスト名で絞る。</li>
<li>規則を<b>意図して変えた</b>ときは、テストの期待値と、この文書・ソースコード説明書の該当箇所を一緒に直す。FrontEnd と BackEnd で同じ規則（権限表・選択値の入力チェック）は両方を直す。</li></ul>''')

B.append(f'<h1 id="c3">3　テストケース（FrontEnd・{n_fe} 件）</h1>' + section('c3', 3, ORDER_FE, FE, 'frontend'))
B.append(f'<h1 id="c4">4　テストケース（BackEnd・{n_be} 件）</h1>' + section('c4', 4, ORDER_BE, BE, 'backend-node'))

B.append('''<h1 id="c5">5　テストの範囲と今後の追加</h1>
<h2 id="c5-1">5.1　テストしている範囲・していない範囲</h2>
''' + table(['対象', '内容', '自動テスト'], [
 ['utils/calc・clinical・date・path', '臨床計算・判定・日付・パス操作', '<span class="tag t-ok">あり</span>'],
 ['model/defaults・ownership・optionMaster', '既定値・整形・旧データ移行・主画面・選択値', '<span class="tag t-ok">あり</span>'],
 ['audit/（画面側）・i18n/translator', '監査ログの差分と表示・翻訳', '<span class="tag t-ok">あり</span>'],
 ['backend security・rules・options', '認証の中核・保存の業務ルール・選択値の入力チェック', '<span class="tag t-ok">あり</span>'],
 ['backend routes/api.ts・auth.ts（API・authenticate・ログイン API）', 'HTTP の入出力、権限 403・401・409 の返し方、監査ログの記録', '<span class="tag t-ng">なし</span>'],
 ['backend db.ts・seed', 'MongoDB への保存・索引・初期投入', '<span class="tag t-ng">なし</span>'],
 ['backend auditDiff.ts', 'サーバー側の差分（画面側と同じ内容だが別ファイル）', '<span class="tag t-ng">なし</span>'],
 ['storage/（Local・Remote）', '保存先の切替・エラーの扱い・401 でのログイン画面', '<span class="tag t-ng">なし</span>'],
 ['state/AppContext', '保存の手順・遷移の確認（取消/キャンセル）・確定ロックの readOnly', '<span class="tag t-ng">なし</span>'],
 ['画面（screens・components）・帳票', '表示・入力・ボタン・検査報告書', '<span class="tag t-ng">なし</span>（手作業の確認）'],
 ['form/（useField・繰り返しボタン）', '参照表示・黄色表示・追加/削除', '<span class="tag t-ng">なし</span>'],
], ['', '', 'c'], ['62mm', None, '26mm']) + '''
<div class="note">BackEnd の業務ルールは関数単位で確かめているが、<b>API がそれらを正しい順で呼んでいるか</b>（例：レポート保存で権限 → version → 確定ロック → 監査の順）は自動では確かめていない。画面はデモ HTML と画面イメージ（tools/demo の Playwright）で目視確認している。</div>
<h2 id="c5-2">5.2　追加を提案するテスト</h2>
''' + table(['優先', '種類', '内容', '方法の例'], [
 ['高', '設定の修正', 'FrontEnd の npm test が動くようにする（2.3）', 'tsconfig.test.json に moduleResolution を追加'],
 ['高', 'API 結合テスト', 'ログイン・401・403・409（version・確定ロック・履歴）・患者削除の 409・監査ログの記録', 'テスト用の MongoDB（例：mongodb-memory-server や docker）に対して HTTP を送る'],
 ['高', '前後の一致テスト', '画面とサーバーで同じ内容のファイル（audit/diff.ts と auditDiff.ts、permissions.ts と security.ts の表）が一致すること', '両ファイルを読み、同じ入力で同じ結果を比べる'],
 ['中', '保存層のテスト', 'RemoteStorageAdapter のエラー変換（401→AuthError、409 の文言）、LocalStorageAdapter の監査 2,000 件', 'fetch・localStorage を差し替えて呼ぶ'],
 ['中', '状態のテスト', '保存の手順（患者 → レポート）、取消/キャンセル、確定中の UNLOCKED 項目', 'AppContext の処理を関数に切り出して呼ぶ'],
 ['中', '画面の E2E', '新規作成 → 入力 → 保存 → 確定 → 報告書、未保存での画面移動の確認、閲覧のみの制限', 'Playwright（tools/demo で導入済み）をデモ HTML またはサーバー版に対して実行'],
 ['低', '上限の検査', 'サーバーが繰り返し項目の件数の上限を検査するようにした場合のテスト', 'rules.ts に検査を追加してから'],
], ['c', '', '', ''], ['11mm', '26mm', None, '58mm']))

B.append('<h1 id="ca">付録 A　テスト ID 一覧</h1>' + table(['ID', 'ファイル', 'テスト名', '結果'],
    [[f'<span class="mono" style="font-size:7.6pt">{r[0]}</span>', f'<span class="mono" style="font-size:7.6pt">{f}</span>', r[1], '合格'] for f in ORDER_FE for r in FE[f][2]] +
    [[f'<span class="mono" style="font-size:7.6pt">{r[0]}</span>', f'<span class="mono" style="font-size:7.6pt">{f}</span>', r[1], '合格'] for f in ORDER_BE for r in BE[f][2]],
    ['nw', 'nw', '', 'c'], ['20mm', '32mm', None, '12mm']))

body = '\n'.join(B)
cv = cover('テストケース説明書', 'テスト機能・目的・方法・確認内容・実行結果', 'DEV-02', [
    ('対象', 'frontend/test 7 ファイル・54 件<br>backend-node/test 3 ファイル・18 件'),
    ('実行結果', '2026-12-02　72 件すべて合格'),
    ('内容', 'テストの方針／実行方法と結果／テストケース（FrontEnd・BackEnd）／テストの範囲と今後の追加'),
    ('版', '1.0（2026-12-02）')])
print(build('テストケース説明書_A4縦', 'テストケース説明書', cv, body))
