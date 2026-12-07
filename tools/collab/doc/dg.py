"""共通の図（A4・A3 で共用）"""
from dc import dot_svg, mmd_svg, F
H = f'''graph [fontname="{F}", fontsize=11, bgcolor="transparent", nodesep=0.3, ranksep=0.4, newrank=true];
 node [fontname="{F}", fontsize=11, shape=box, style="rounded,filled", fillcolor="#ffffff", color="#7986cb", margin="0.10,0.05"];
 edge [fontname="{F}", fontsize=9.5, color="#5d6b86", fontcolor="#283593", arrowsize=0.6];'''

def arch():
    return dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.35;
 subgraph cluster_a {{ label="端末 A（秘書：編集のみ）"; fontname="{F}"; fontsize=11; style="rounded,dashed"; color="#90a4ae";
   a1 [label="画面（12 画面・入力部品）"]; a2 [label="AppContext\\ndraft／original\\n（version を含む）", fillcolor="#fff8e1"]; a1 -> a2 [dir=both]; }}
 subgraph cluster_b {{ label="端末 B（医師：編集・確定・照合）"; fontname="{F}"; fontsize=11; style="rounded,dashed"; color="#90a4ae";
   b1 [label="画面（12 画面・入力部品）"]; b2 [label="AppContext\\ndraft／original\\n（version を含む）", fillcolor="#fff8e1"]; b1 -> b2 [dir=both]; }}
 subgraph cluster_s {{ label="BackEnd（Node.js・Express）"; fontname="{F}"; fontsize=11; style="rounded"; color="#2e7d32";
   s1 [label="① 認証（トークン）\\n② 権限（役割）", fillcolor="#e8f5e9"];
   s2 [label="③ version の照合\\n（checkVersion）", fillcolor="#ffebee", color="#c62828"];
   s3 [label="④ 業務ルール\\n確定ロック・登録履歴", fillcolor="#e8f5e9"];
   s4 [label="⑤ 条件付き置換\\nreplaceOne(_id ＋ version)", fillcolor="#ffebee", color="#c62828"];
   s5 [label="⑥ 監査ログ（成功時のみ）", fillcolor="#e8f5e9"];
   s1 -> s2 -> s3 -> s4 -> s5; {{rank=same; s1; s2; s3; s4; s5}} }}
 db [label="MongoDB\\ncath_reports・patients\\n1 検査 ＝ 1 文書\\n{{ _id, version, … }}", shape=cylinder, fillcolor="#e3f2fd", color="#1565c0"];
 a2 -> s1 [label="PUT /reports/:id\\n文書全体 ＋ version"]; b2 -> s1 [label="PUT（同じ文書）"];
 s4 -> db [label="一致したときだけ置換\\nversion ＋1"];
 s2 -> a2 [label="409 版が違う", color="#c62828", fontcolor="#c62828", style=dashed, constraint=false];
 db -> a2 [label="GET（開く時だけ）", style=dotted]; db -> b2 [label="GET（開く時だけ）", style=dotted];
}}''')

def seq_s1():
    return mmd_svg('''sequenceDiagram
  autonumber
  participant A as 端末A（秘書）
  participant S as BackEnd
  participant D as MongoDB
  participant B as 端末B（医師）
  A->>S: GET /reports/rp-004
  S->>D: findOne
  S-->>A: 文書（version 0）
  B->>S: GET /reports/rp-004
  S-->>B: 文書（version 0）
  Note over A,B: 2 人とも version 0 の写し（draft）を編集。互いの入力は見えない
  A->>S: PUT（疾病を変更・version 0）
  S->>D: replaceOne(_id, version 0) → version 1
  S-->>A: 200 保存しました（version 1）
  B->>S: PUT（治療方針を変更・version 0）
  Note over S: 保存済みは version 1 ≠ 送られた 0
  S-->>B: 409 このレポートは他の端末で更新されています
  Note over B: 画面は変わらず（保存 ● のまま）。赤いトースト 5 秒
  B->>S: 開き直す（取消 → GET）
  S-->>B: 文書（version 1・A の変更入り）
  B->>S: PUT（治療方針を入れ直す・version 1）
  S-->>B: 200（version 2）A と B の変更が両方残る''', 'seq_s1')

def seq_s2():
    return mmd_svg('''sequenceDiagram
  participant A as 端末A
  participant S as BackEnd（1 プロセス・非同期）
  participant D as MongoDB
  participant B as 端末B
  A->>S: PUT（version 3）
  B->>S: PUT（version 3）ほぼ同時
  S->>D: findOne（A の処理）→ version 3
  S->>D: findOne（B の処理）→ version 3
  Note over S: checkVersion は A・B とも通過（読んだ時点では一致）
  S->>D: A：replaceOne({_id, version:3}) → 一致 1 件
  D-->>S: version 4 に置換
  S->>D: B：replaceOne({_id, version:3}) → 一致 0 件
  Note over S: matchedCount = 0 → 409（2 段目で検出）
  S-->>A: 200（version 4）
  S-->>B: 409 このレポートは他の端末で更新されています''', 'seq_s2')

def seq_lock():
    return mmd_svg('''sequenceDiagram
  participant A as 端末A（秘書）
  participant S as BackEnd
  participant B as 端末B（医師）
  Note over A,B: 2 人とも「入力中」の version 2 を開いている
  B->>S: PUT status=確定（version 2）
  S-->>B: 200（version 3・確定）
  A->>S: PUT 内容を変更（version 2）
  S-->>A: 409 他の端末で更新されています（version の照合が先）
  A->>S: 開き直す → 確定・version 3
  Note over A: 画面は全項目が読取専用・ロックの帯。確定ボタンは押せない（権限なし）
  A->>S: （API で）内容を変更して PUT version 3
  S-->>A: 409 確定済みのため編集できません
  A->>S: （API で）status=入力中 にして PUT
  S-->>A: 403 この操作の権限がありません（確定・確定解除）''', 'seq_lock')

def seq_del():
    return mmd_svg('''sequenceDiagram
  participant A as 端末A（医師 佐藤）
  participant S as BackEnd
  participant B as 端末B（医師 山田）
  Note over A,B: 2 人とも「入力中」のレポート（version 7・登録履歴 8 件）を開いている
  B->>S: DELETE /reports/rp-1
  Note over S: version は照合しない（確定済みだけ 409）
  S-->>B: 204 削除
  A->>S: PUT（version 7）
  Note over S: 保存済みが無い → checkVersion は 0 を返す → 新規作成として insertOne
  S-->>A: 200（version 0）CREATE_REPORT
  Note over S: stampHistory(oldLength=0) が登録履歴 8 件すべての記録者を「佐藤 健一」に書き換える''', 'seq_del')

def fe_state():
    return dot_svg(f'''digraph G {{ {H} rankdir=TB; nodesep=0.5; ranksep=0.45;
 n0 [label="未選択\\n（draft なし）", fillcolor="#eceff1"];
 n1 [label="表示中\\noriginal ＝ draft\\n保存ボタン：通常", fillcolor="#e8f5e9"];
 n2 [label="編集中\\nisDirty\\n保存 ● 赤く点滅", fillcolor="#fff8e1"];
 n3 [label="保存中\\n（状態の表示なし）", fillcolor="#e3f2fd", style="rounded,dashed,filled"];
 n4 [label="409 の後\\n入力は残る・保存 ● のまま\\n赤トースト 5 秒", fillcolor="#ffebee", color="#c62828"];
 n5 [label="移動の確認\\n「取消」「キャンセル」", fillcolor="#f3e5f5"];
 n6 [label="黄色表示\\n（変更欄を強調）", fillcolor="#fffde7"];
 n7 [label="確定ロック／閲覧のみ\\n全項目 読取専用・帯", fillcolor="#fce4ec"];
 n0 -> n1 [label="開く（GET）"]; n1 -> n2 [label="入力"]; n2 -> n3 [label="保存・Ctrl+S"];
 n3 -> n1 [label="200：返却値で\\noriginal と version を更新\\n一覧を取り直す"];
 n3 -> n4 [label="409", color="#c62828", fontcolor="#c62828"];
 n4 -> n3 [label="もう一度保存\\n→ 同じ 409", style=dashed];
 n4 -> n5 [label="一覧・他画面・\\n前後のレコード"]; n2 -> n5 [label="移動"];
 n5 -> n6 [label="キャンセル"]; n6 -> n5 [label="移動"];
 n5 -> n0 [label="取消（入力を捨てる）\\n→ 一覧"];
 n0 -> n7 [label="開いたら確定済み\\nまたは閲覧の権限"];
}}''')
