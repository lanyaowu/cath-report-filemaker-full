"""DV-AU 監査ログ（検査ログ）機能（A3 横・1 枚）"""
from common import page, to_pdf, dot_svg
from fx import H, img, tbl, box, tag, CSS

FLOW = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.38; nodesep=0.35;
 U [label=<<B>利用者の操作</B><BR/><FONT POINT-SIZE="8">ログイン・閲覧・保存・削除<BR/>マスタ・選択値の更新</FONT>>, fillcolor="#e8eaf6"];
 subgraph cluster_s {{ label=<<B>サーバー（backend-node）</B>>; style="rounded,filled"; fillcolor="#f5f7fb"; color="#9fa8da";
   A [label=<<B>認証・権限</B><BR/><FONT POINT-SIZE="8">auth.ts</FONT>>];
   B [label=<<B>業務の処理</B><BR/><FONT POINT-SIZE="8">routes/api.ts</FONT>>];
   D [label=<<B>auditDiff(前, 後)</B><BR/><FONT POINT-SIZE="8">変わった項目を抽出</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
   W [label=<<B>audit(req, action, …)</B><BR/><FONT POINT-SIZE="8">1 件を追記（失敗しても業務は続ける）</FONT>>, fillcolor="#ede7f6", color="#6a1b9a"];
 }}
 DB [label=<<B>audit_log</B><BR/><FONT POINT-SIZE="8">MongoDB・追記のみ</FONT>>, shape=cylinder, fillcolor="#ede7f6", color="#6a1b9a"];
 V1 [label=<<B>監査ログ画面</B><BR/><FONT POINT-SIZE="8">GET /audit（管理者）</FONT>>, fillcolor="#e3f2fd"];
 V2 [label=<<B>項目ごとの変更履歴</B><BR/><FONT POINT-SIZE="8">GET /reports/:id/history</FONT>>, fillcolor="#e3f2fd"];
 U -> A -> B; B -> D [label="保存"]; D -> W; B -> W [label="閲覧・削除など"]; A -> W [label="ログイン"]; W -> DB; DB -> V1 [dir=back, label="読む"]; V2 -> DB [label="読む", dir=back]; {{rank=same; A; B}} {{rank=same; D; W}} {{rank=same; V1; V2; DB}}
}}''')

ACT = [
    ('LOGIN／LOGOUT', 'ログイン／ログアウト', 'user', '－'), ('LOGIN_FAILURE', 'ログイン失敗', 'user', '－'), ('LOGIN_LOCKED', 'ログインのロック（5 回失敗で 15 分）', 'user', '－'),
    ('VIEW_PATIENT', '患者の閲覧', 'patient', '－'), ('VIEW_REPORT', 'レポートの閲覧', 'report', '－'),
    ('CREATE_／UPDATE_PATIENT', '患者の登録・更新', 'patient', '○'), ('DELETE_PATIENT', '患者の削除', 'patient', '－'),
    ('CREATE_／UPDATE_REPORT', 'レポートの作成・更新。detail に status:入力中→確定・verified', 'report', '○'),
    ('DELETE_REPORT', 'レポートの削除（確定済みは不可）', 'report', '－'), ('UPDATE_MASTERS', 'マスタの更新', 'masters', '－'),
    ('UPDATE_OPTIONS', '選択値マスタの更新（要約：追加・使用停止・表示名・並べ替え）', 'option', '○'), ('SEED', 'サンプルデータの投入', 'all', '－'),
]
act = tbl(['action（15 種）', '意味', '対象', '項目'], [[f'<code>{a}</code>', b, c, d] for a, b, c, d in ACT], 'nw')

ENT = [('at', '日時（UTC の ISO）'), ('username／displayName', '利用者'), ('action', '操作（上の 15 種）'), ('targetType／targetId', '対象の種類と ID'),
       ('detail', '補足（状態の変化・選択値の要約など）'), ('ip', '接続元'), ('changeCount', '変わった項目の数'), ('changes[]', '{ path, before, after }（項目があるときだけ）')]
ent = tbl(['項目', '内容'], [[f'<code>{a}</code>', b] for a, b in ENT], 'nw')

col1 = box('① 記録の流れ', f'<div class="dg" style="height:74mm">{FLOW}</div><p class="muted">デモ・Local Storage 版はブラウザ内（<code>cath.audit</code>）に最新 2,000 件だけ残す（体験用）</p>') + \
    box('② 記録する操作', act + '<p class="muted">印刷（検査報告書）と一覧の CSV 出力は記録しない</p>')

col2 = box('③ データモデル（audit_log の 1 件 ＝ AuditEntry）', ent +
           '<p style="margin-top:1mm"><b>索引</b>：<code>at↓</code>／<code>username, at↓</code>／<code>targetType, targetId, at↓</code></p>') + \
    box('④ 変わった項目の取り出し（auditDiff）', '''<ul>
<li>保存の前後の JSON を「パス → 文字列」に平らにして比べる。配列は番号（<code>pci.lesions.0.target</code>）</li>
<li>記録しない：先頭の <code>version・updatedAt・createdAt・history・_id</code> と、どこにあっても <code>dataUrl</code>（画像本体）</li>
<li><code>null</code>・<code>false</code>・項目なしは空と同じ（チェックを外すと true→空 で記録）</li>
<li>値は 200 文字まで、1 回の保存で 1,000 項目まで。新規は空でない項目だけ</li>
<li>同じ規則を FrontEnd（<code>audit/diff.ts</code>）と BackEnd（<code>auditDiff.ts</code>）で二重に持つ</li>
<li>画面ではパスを日本語に直す（<code>audit-labels.json</code>：例 <code>cathRecord.body.height</code> → カテ記録 › 身体所見 › 身長）</li></ul>''') + \
    box('⑤ API', tbl(['API', '権限', '内容'], [
        ['<code>GET /api/audit</code>', '管理者（audit）', '期間（日本時間の日付）・利用者・操作・対象・対象 ID で絞り込み。新しい順、既定 500 件・最大 5,000 件。<code>withChanges=true</code> で変わった項目も返す'],
        ['<code>GET /api/reports/:id/history</code>', '閲覧（read）', 'そのレポートと患者の、作成・削除と項目が変わった更新。新しい順・最大 1,000 件'],
        ['（更新・削除の API）', '－', '<b>無い</b>（追記のみ）'],
    ], 'nw')) + \
    box('⑧ 記録の例（レポートを 1 回保存）', '''<pre class="js">{ "at": "2026-12-03T09:28:41.512Z",
  "username": "admin", "displayName": "管理者",
  "action": "UPDATE_REPORT", "targetType": "report", "targetId": "rp-004",
  "detail": "", "ip": "10.0.0.21", "changeCount": 2,
  "changes": [
    { "path": "cathRecord.body.height", "before": "158", "after": "160" },
    { "path": "cathRecord.body.weight", "before": "85",  "after": "83" } ] }</pre>
<p class="muted">確定したときは detail が「status:入力中→確定」、changes に <code>status</code> の変化も入る</p>''')

col3 = box('⑥ 画面', f'''<p><b>監査ログ（トップバー・管理者のみ）</b>：期間・利用者・操作・対象・対象 ID で検索。「変更項目」の ▼ で項目・変更前・変更後を開く。CSV 出力（UTF-8 BOM、変更は 1 項目 1 行）</p>
{img('m_audit.png')}
<p><b>項目ごとの変更履歴（サイドメニュー・閲覧の権限）</b>：保存ごとに項目・変更前（赤）・変更後（緑）。患者情報の変更も表示、区分で絞り込み、確定・確定解除と確定解除後の変更に印、CSV 出力</p>
{img('m_history.png')}''') + \
    box('⑦ 注意と限界', '''<ul>
<li>記録に失敗しても保存などの業務は止めない（サーバーのログにだけ残る）</li>
<li>改ざんの検出・保存期間・古い記録の整理は無い</li>
<li>報告書の印刷・一覧の CSV 出力は記録しない（閲覧は VIEW_REPORT・VIEW_PATIENT で記録済み）</li>
<li>配列の行を削除すると後ろの行の番号がずれ、多くの項目が「変わった」と記録される</li>
<li>変更履歴の記録を始める前に保存したレポートは、その後の保存から記録される</li></ul>''', 'warn') + \
    box('⑨ 役割と見られる範囲', tbl(['役割', '監査ログ画面', '項目ごとの変更履歴'], [['管理者', '○（全記録・CSV）', '○'], ['医師・秘書・閲覧', '－（ボタンが灰色）', '○（開いたレポートの分）']]))

body = f'<div class="wrap" style="grid-template-columns:124mm 132mm 1fr"><div class="col">{col1}</div><div class="col">{col2}</div><div class="col">{col3}</div></div>'
html = page('監査ログ（検査ログ）機能', '誰が・いつ・何を・どの項目をどう変えたかを、追記のみで残す。記録の流れ・操作 15 種・データ・差分の規則・API・画面を 1 枚で',
            'DV-AU', body, 'ソース：backend-node/src（auth.ts・auditDiff.ts・routes/api.ts・db.ts）、frontend/src（audit/・components/dialogs/AuditDialog・ReportHistoryDialog・storage/LocalStorageAdapter）。画面はデモ（管理者）', CSS)
print(to_pdf('10_監査ログ機能_開発者', html))
