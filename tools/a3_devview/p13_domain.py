"""DV-DM Domain Model（A3 横・1 枚）"""
from common import page, to_pdf, dot_svg
from fx import H, tbl, box, tag, CSS

CTX = '''<div class="ctx">
<div class="zn core"><div class="zt">中核ドメイン：カテ検査の記録</div><div class="ch big">カテレポート<small>CathReport 集約</small></div><div class="ch">臨床の判定・計算<small>clinical.ts・calc.ts</small></div></div>
<div class="zn sup"><div class="zt">支援ドメイン</div><div class="ch">患者<small>Patient 集約</small></div><div class="ch">マスタ<small>医師・病院・デバイス</small></div><div class="ch">選択値マスタ<small>OptionCategory</small></div></div>
<div class="zn gen"><div class="zt">汎用ドメイン</div><div class="ch">認証・権限<small>AuthUser・Role</small></div><div class="ch">監査<small>AuditEntry（追記のみ）</small></div></div>
<div class="zn ext"><div class="zt">外部（未接続）</div><div class="ch">電子カルテ・装置・J-PCI・DICOM</div></div></div>
<table class="t rel"><tr><th>つながり</th><th>しかた</th></tr>
<tr><td>カテレポート → 患者</td><td><code>patientRef</code>（ID）。患者を開くと同じ患者のレポートを一覧</td></tr>
<tr><td>カテレポート → 選択値</td><td>コードで保存。表示名は読むときに引く</td></tr>
<tr><td>カテレポート → マスタ</td><td>医師名・デバイス名などを<b>名前のまま</b>保存</td></tr>
<tr><td>カテレポート → 判定・計算</td><td>画面で関数を呼ぶ（保存される値と表示だけの値がある）</td></tr>
<tr><td>認証・監査</td><td>すべての操作を権限で検査し、変更を監査ログに追記</td></tr></table>'''

AGG = '''<div class="agg">
<div class="ag pt"><div class="at">Patient 集約</div><div class="root">Patient<span>ルート（id）</span></div>
<ul><li>patientId（病院 ID・一意）・氏名・フリガナ・性別・生年月日</li><li>連絡先・保険・アレルギー・感染症・DNAR</li><li>既往歴・家族歴・内服・主治医・紹介元</li><li>admissions[ ]（病歴総括）</li></ul></div>
<div class="arrow">patientRef<br>（ID で参照）<br>◀━━━</div>
<div class="ag rp"><div class="at">CathReport 集約（1 検査 ＝ 1 文書）</div><div class="root">CathReport<span>ルート（id）・status・verified・version・header・history[ ]</span></div>
<div class="secs"><div>cathRecord<small>カテ記録</small></div><div>cagLvg<small>CAG・LVG</small></div><div>pci<small>lesions[ ]≤5 → device.items[ ]≤10</small></div>
<div>pressureIvus<small>pressure[ ] ⇔ lesions[ ]≤5</small></div><div>pcps<small>PCPS</small></div><div>conference<small>カンファレンス</small></div>
<div>mace[ ]<small>≤5</small></div><div>images[ ]<small>画像（data URL）</small></div><div>restudy<small>Restudy</small></div></div></div></div>
<div class="others"><b>集約の外のモデル</b>：Masters（医師・病院・デバイス）／OptionCategory（選択値マスタ・version）／AuthUser（users.json・役割）／AuditEntry（audit_log・追記のみ）</div>'''

LIFE = dot_svg(f'''digraph G {{ {H} rankdir=LR; ranksep=0.45; nodesep=0.3;
 N [label="新規（未保存）", style="rounded,dashed"]; I [label=<<B>入力中</B>>, fillcolor="#fff8e1", color="#c9a400"]; C [label=<<B>確定</B><BR/><FONT POINT-SIZE="8.5">全項目ロック</FONT>>, fillcolor="#fce4ec", color="#c2185b"];
 D [label="削除", shape=octagon, fillcolor="#eceff1", color="#90a4ae"];
 N -> I [label="保存（edit）"]; I -> I [label="保存（edit）"]; I -> C [label="確定（confirm）\\n確定前の確認"]; C -> I [label="確定解除（confirm）"]; I -> D [label="deleteReport"];
 V1 [label="未照合"]; V2 [label=<<B>照合済</B>>, fillcolor="#e8f5e9", color="#2e7d32"]; V1 -> V2 [label="照合（verify）"]; V2 -> V1 [label="照合を外す"];
}}''')

UL = [('カテレポート', 'CathReport', '1 回のカテ検査の記録。1 文書'), ('患者', 'Patient', 'patientId ＝ 病院 ID（一意）'), ('施行日', 'header.studyDate', '年齢などの基準日'),
      ('病変（Target）', 'pci.lesions[n]', 'PCI の治療単位。番号で区別'), ('セグメント', 'cag.segments（RCA1・LAD6 など）', 'AHA 分類の冠動脈の区域'),
      ('デバイス', 'device.items[n]', '病変ごとの使用機器'), ('確定／入力中', 'status', '確定で全項目ロック'), ('照合', 'verified', '入力内容の照合済み'),
      ('登録履歴', 'history[ ]', '保存・作成の記録（追加のみ）'), ('版', 'version', '同時更新の検知'), ('主画面', 'OWNERSHIP（24 件）', '共有項目を編集する画面'),
      ('選択値', 'OptionItem.code', 'レポートに保存されるコード'), ('監査ログ', 'AuditEntry', '誰が・いつ・何を')]
ul = tbl(['業務のことば', 'コード', '意味'], [[a, f'<code>{b}</code>', c] for a, b, c in UL], 'nw')

S, W, D = tag('サーバー', '#1565c0'), tag('画面のみ', '#ef6c00'), tag('警告のみ', '#8d6e63')
DB = tag('DB', '#2e7d32')
INV = [
    ('患者 ID・氏名は必須', S + W, '400／必須の欄はピンク'), ('patientId は一意', DB, '一意の索引'),
    ('確定済みは内容を変えられない', S + W, '409／全欄を読み取り専用'), ('状態の変更は confirm、照合は verify の権限', S + W, '403／ボタンを灰色'),
    ('登録履歴は追加のみ', S, '409。記録者はサーバーが付ける'), ('版が一致しない保存は拒否', S, '409（楽観ロック）'),
    ('確定済みは削除できない', S, '409'), ('レポートのある患者は削除できない', S, '409（集約をまたぐ唯一の検査）'), ('選択値のコードは変更・削除しない', S + W, '400／使用停止で運用'),
    ('繰り返し項目の件数の上限', W, 'LIST_MAX。サーバーは検査しない'), ('Pressure と IVUS の病変数は同じ', W, '連動ボタン・読込時の fitPair'),
    ('確定前に必須項目を入れる', D, '確定前の確認（このまま確定できる）'), ('Type・成否は自動判定と一致', D, '確定前の確認'),
    ('監査ログは追記のみ', S, '更新・削除の API が無い'),
]
inv = tbl(['不変条件', '守る場所', '方法'], [list(r) for r in INV])

col1 = box('① コンテキストの全体像', f'{CTX}') + \
    box('② ユビキタス言語（業務のことば ⇔ コード）', ul)
col2 = box('③ 集約と構成要素', f'{AGG}<p class="muted">集約をまたぐ参照は ID・コード・名前（オブジェクトの参照は持たない）。保存・版・ロックは集約（文書）単位。セクションの中の配列は番号で区別し、共通の ID は無い</p>') + \
    box('④ レポートのライフサイクル', f'<div class="dg" style="height:66mm">{LIFE}</div><p class="muted">（ ）は必要な権限。確定中も状態・照合・登録者は変えられる。サーバーは rules.ts の checkReportSave で検査</p>')
col3 = box('⑤ 不変条件と守る場所', inv) + \
    box('⑥ 実装の対応（DDD の役割）', tbl(['役割', '実装'], [
        ['ファクトリ', '<code>model/defaults.ts</code>（create…・normalizeReport：既定値で補い旧データを移行）'],
        ['ドメインサービス', '<code>utils/clinical.ts・calc.ts</code>（純粋関数。<b>画面側だけ</b>）'],
        ['リポジトリ', '<code>storage/</code> の StorageAdapter（Local・Remote を差し替え）'],
        ['ルール（サーバー）', '<code>backend-node/src/rules.ts・security.ts・options.ts</code>'],
        ['アプリケーション', '<code>state/AppContext.tsx</code>（開く・保存・確定・画面移動）'],
    ], 'nw')) + \
    box('⑦ モデルの課題', '''<ul>
<li>病変に共通の ID が無く、名前の一致・番号でつないでいる（名前の変更や行の削除で QCA 取得・画像との対応が切れる）</li>
<li>病変数が 3 か所（PCI 基本・J-PCI・CAG の病変枝数）にあり連動しない</li>
<li>患者とレポートは別々に保存（1 回のトランザクションではない）</li>
<li>臨床の判定は画面側だけで、サーバーは使わない。算出して保存する値と、表示だけの値が混在</li></ul>''', 'warn')

CSS2 = '''
.ctx { display: grid; grid-template-columns: 1fr 1fr; gap: 1.6mm; }
.zn { border-radius: 1.8mm; padding: 1.2mm 1.6mm; display: flex; flex-wrap: wrap; gap: 1.2mm; align-content: flex-start; }
.zt { width: 100%; font-size: 8.4pt; font-weight: 700; }
.core { grid-column: 1 / span 2; background: #fff3e0; border: 1.4px solid #ef6c00; } .core .zt { color: #e65100; }
.sup { background: #e3f2fd; border: 1.2px solid #1565c0; } .sup .zt { color: #0d47a1; }
.gen { background: #f3e5f5; border: 1.2px solid #6a1b9a; } .gen .zt { color: #4a148c; }
.ext { grid-column: 1 / span 2; background: #fafafa; border: 1.2px dashed #90a4ae; } .ext .zt { color: #607d8b; }
.ch { background: #fff; border: 1px solid #c5cae9; border-radius: 1.2mm; padding: .6mm 1.6mm; font-size: 8.4pt; font-weight: 700; }
.ch small { display: block; font-weight: 400; font-size: 7.2pt; color: #5c6e76; }
.ch.big { font-size: 10pt; border-color: #ef6c00; }
table.rel { margin-top: 1.6mm; }
.agg { display: grid; grid-template-columns: 46mm 16mm 1fr; gap: 1.4mm; align-items: stretch; }
.ag { border-radius: 1.8mm; padding: 1.4mm 1.8mm; }
.pt { background: #eef5fc; border: 1.4px solid #5b8cc0; } .rp { background: #fff8ef; border: 1.4px solid #ef6c00; }
.at { font-size: 9pt; font-weight: 700; color: #1a237e; margin-bottom: 1mm; }
.root { background: #fff; border: 1.4px solid #3949ab; border-radius: 1.2mm; padding: .8mm 1.6mm; font-weight: 700; font-size: 10pt; margin-bottom: 1.2mm; }
.root span { display: block; font-weight: 400; font-size: 7.4pt; color: #455a64; }
.ag ul { padding-left: 3.6mm; margin: 0; } .ag li { font-size: 8pt !important; }
.arrow { align-self: center; text-align: center; font-size: 7.8pt; color: #1565c0; font-weight: 700; line-height: 1.3; }
.secs { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1mm; }
.secs div { background: #fff; border: 1px solid #ffcc80; border-radius: 1mm; padding: .5mm 1.2mm; font-size: 8.2pt; font-weight: 700; font-family: monospace; }
.secs small { display: block; font-family: inherit; font-weight: 400; font-size: 7pt; color: #5c6e76; }
.others { margin-top: 1.4mm; font-size: 8pt; background: #f5f7fb; border: 1px solid #d6dae9; border-radius: 1.2mm; padding: 1mm 1.6mm; }
'''
body = f'<div class="wrap" style="grid-template-columns:120mm 150mm 1fr"><div class="col">{col1}</div><div class="col">{col2}</div><div class="col">{col3}</div></div>'
html = page('Domain Model（ドメインモデル）', '中核・支援・汎用のドメイン、ことば、集約、ライフサイクル、不変条件と守る場所、実装の対応、課題を 1 枚で',
            'DV-DM', body, 'ソース：frontend/src（types/model.ts・model/defaults.ts・model/ownership.ts・utils・storage・state）、backend-node/src（rules.ts・security.ts・options.ts・db.ts）', CSS + CSS2)
print(to_pdf('13_DomainModel_開発者', html))
