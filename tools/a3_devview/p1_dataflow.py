from common import page, to_pdf, mmd_svg

SEQ = '''sequenceDiagram
  autonumber
  participant UI as 入力部品<br/>TextF ほか（form/fields）
  participant FC as FormContext<br/>useField
  participant AC as AppContext<br/>（state）
  participant SA as RemoteStorageAdapter<br/>（storage）
  participant MW as authenticate<br/>（auth.ts）
  participant API as upsertReport<br/>（routes/api.ts）
  participant RU as rules.ts
  participant DB as MongoDB
  UI->>FC: onChange(値)
  FC->>AC: form.set(フルパス, 値)
  Note over FC,SA: setDraft(setAt(draft, パス, 値))<br/>isDirty = !deepEqual(draft, original)
  AC-->>UI: 再描画（保存ボタン ●・計算値 Calc は描画時に計算）
  UI->>AC: 保存ボタン → save()
  Note over FC,SA: can('edit')・必須（患者ID・氏名・施行日）<br/>history に「保存（画面名）」を追加
  AC->>SA: savePatient(p)（患者が変わったときだけ）
  AC->>SA: saveReport(r)（version 付き）
  SA->>MW: PUT /api/reports/:id  Authorization: Bearer
  MW->>MW: verifyToken・users.json の最新の役割
  MW-->>SA: 401（不正・期限切れ）→ AuthError
  MW->>API: req.user
  API->>DB: findOne 患者（patientRef）・旧文書
  API->>RU: requirePermission(edit)・checkVersion・checkReportSave・stampHistory
  RU-->>API: RuleError 403／409
  API->>DB: replaceOne({_id, version: 旧}) ／ insertOne
  API->>DB: audit_log.insertOne（auditDiff(旧, 新)）
  API-->>SA: 200 保存後の文書（version+1）
  SA-->>AC: CathReport
  Note over FC,SA: loadDraft（draft = original = 返された文書）<br/>refresh() で一覧を再取得 → トースト
'''

CSS = '''
.g { height: 100%; display: grid; grid-template-columns: 1fr 112mm; gap: 4mm; }
.right { display: flex; flex-direction: column; gap: 2.6mm; min-height: 0; }
.right .box { flex: none; }
.shape { display: grid; grid-template-columns: 1fr; gap: 1mm; }
.sh { display: flex; align-items: stretch; gap: 1.5mm; font-size: 8.2pt; }
.sh .a { flex: 0 0 30mm; background: #eceef8; border: 1px solid #c5cae9; border-radius: 1.2mm; padding: .8mm 1.5mm; font-weight: 700; color: #1a237e; }
.sh .b { flex: 1; border: 1px dashed #c5cae9; border-radius: 1.2mm; padding: .8mm 1.5mm; line-height: 1.4; }
'''

body = f'''<div class="g">
<div class="panel"><h2>A．保存の流れ（1 項目の入力から MongoDB・監査ログまで）</h2><div class="fig">{mmd_svg(SEQ, 'save')}</div></div>
<div class="right">
  <div class="box"><h3>B．読込の流れ</h3><ol>
    <li><code>refresh()</code>：<code>listPatients</code>・<code>listReports</code>（画像本体を除く）・<code>getMasters</code> を並列取得 → <code>getOptionMasters</code> を <code>mergeWithDefaults</code></li>
    <li><code>openReport(id)</code>（<code>guard</code> 経由）：<code>getReport</code> → <code>getPatient(patientRef)</code></li>
    <li>アダプターが <code>normalizeReport</code>：<code>mergeDefaults</code> → <code>fitList/fitPair</code> → <code>migrateReport</code>（旧データの移行）</li>
    <li><code>loadDraft({{patient, report}})</code>：draft と original に同じ値、highlight を解除</li></ol></div>
  <div class="box"><h3>C．データの形が変わる所</h3><div class="shape">
    <div class="sh"><span class="a">MongoDB 文書</span><span class="b"><code>_id</code>・<code>version</code>・<code>createdAt</code>／<code>updatedAt</code>。<code>toDoc</code>／<code>fromDoc</code> で <code>_id</code>⇄<code>id</code></span></div>
    <div class="sh"><span class="a">API の JSON</span><span class="b"><code>withVersion</code> で version を数値化。一覧は <code>images.dataUrl</code> を除く（<code>projection</code>）</span></div>
    <div class="sh"><span class="a">画面のモデル</span><span class="b"><code>normalizeReport</code> で全項目・可変長配列に整える（DB の移行は不要）</span></div>
    <div class="sh"><span class="a">編集の単位</span><span class="b"><code>Draft = {{patient, report}}</code>。入力部品はパス（<code>report.pci.lesions.0.target</code>）で読み書き</span></div>
    <div class="sh"><span class="a">計算値</span><span class="b">BSA・年齢・手技時間・D2B などは描画時に計算し保存しない。LVG・CAG 病変枝数などは「算出」ボタンで保存値に書く</span></div>
    <div class="sh"><span class="a">監査の差分</span><span class="b"><code>auditDiff</code>：平坦化したパスごとの前/後。version・履歴・画像本体は除外、値は 200 文字、1,000 件まで</span></div></div></div>
  <div class="box"><h3>D．エラーの流れ</h3>
    <table class="t"><tr><th>応答</th><th>発生場所</th><th>画面での扱い</th></tr>
      <tr><td>401</td><td>authenticate</td><td><code>AuthError</code> → <code>onUnauthorized</code> → ログイン画面。<b>draft は残る</b></td></tr>
      <tr><td>403</td><td>allow・requirePermission</td><td>サーバーの文言をトースト</td></tr>
      <tr><td>409</td><td>checkVersion・replaceOne 0 件・確定ロック・履歴</td><td>トースト。再読込して入れ直す</td></tr>
      <tr><td>400</td><td>必須・患者なし・選択値チェック</td><td>トースト</td></tr>
      <tr><td>429</td><td>ログイン失敗の制限</td><td>ログイン画面に表示</td></tr>
      <tr><td>413・500</td><td>server.ts の共通処理</td><td>「サーバーエラー」としてトースト</td></tr></table></div>
  <div class="box"><h3>E．設計上の注意</h3><ul>
    <li>患者とレポートは<b>2 回の別々の保存</b>（トランザクションなし）。レポートが 409 でも患者は保存済み</li>
    <li>同時更新は <code>checkVersion</code> と <code>replaceOne</code> の条件の<b>二重</b>で検知</li>
    <li>Local Storage 版は同じ流れをブラウザ内で行う（レポートの version 照合なし・監査は 2,000 件）</li></ul></div>
</div></div>'''

html = page('データフロー図', '入力 1 件が、どの関数・モジュールを通って保存され、どこで形を変え、どこでエラーになるか', 'DV-DF', body,
            '関数名はソースのもの（state/AppContext.tsx・form/FormContext.tsx・storage/RemoteStorageAdapter.ts・backend-node/src/auth.ts・routes/api.ts・rules.ts）。', CSS)
print(to_pdf('01_データフロー図_開発者', html))
