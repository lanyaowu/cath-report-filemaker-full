#!/usr/bin/env python3
"""A3 横の図 3 枚（データフロー図・ワークフロー図・アプリ構成図）を作る。
Graphviz で SVG を作り、HTML に載せて Chrome で PDF に印刷する。"""
import pathlib, subprocess, html

OUT = pathlib.Path(__file__).parent / 'out'
OUT.mkdir(exist_ok=True)
F = 'Noto Sans CJK JP'
DATE = '2026-12-01'

HEAD = f'''  graph [fontname="{F}", fontsize=12, bgcolor="transparent", pad=0.15, nodesep=0.3, ranksep=0.5, newrank=true];
  node [fontname="{F}", fontsize=11, shape=box, style="rounded,filled", fillcolor="white", color="#7f939c", penwidth=1.2, margin="0.14,0.06"];
  edge [fontname="{F}", fontsize=9.5, color="#5d7b86", fontcolor="#33515c", penwidth=1.2, arrowsize=0.7];
'''

# 色
C_USER = ('#fff7d6', '#c9a227')
C_FE = ('#e6f0fa', '#5b8cc0')
C_BE = ('#eaf3ec', '#4c9a5a')
C_DB = ('#ffffff', '#4c9a5a')
C_LS = ('#fdf1e2', '#d08a3a')
C_AUD = ('#f3ecf8', '#8a63b0')

def n(fill_col):
    return f'fillcolor="{fill_col[0]}", color="{fill_col[1]}"'

def small(t):
    return f'<FONT POINT-SIZE="8.5" COLOR="#444455">{t}</FONT>'

# =====================================================================
# 1. データフロー図
# =====================================================================
DFD = 'digraph G {\n' + HEAD + f'''  rankdir=TB; ranksep=0.55; nodesep=0.35;

  // 外部
  user [label=<<B>利用者</B><BR/>{small("管理者・医師・秘書・閲覧")}>, shape=box, style="filled,bold", {n(C_USER)}, penwidth=1.8];
  printer [label=<<B>紙・PDF</B><BR/>{small("検査報告書（A4）")}>, shape=note, {n(C_USER)}];
  csvf [label=<<B>CSV ファイル</B><BR/>{small("監査ログ・変更履歴")}>, shape=note, {n(C_USER)}];

  subgraph cluster_fe {{ label=<<B>FrontEnd（ブラウザ・React SPA）</B>>; style="rounded,filled"; fillcolor="#f5f9fd"; color="#9db8d6"; fontsize=13;
    p1 [label=<<B>P1 ログイン</B><BR/>{small("LoginScreen・auth/session")}>, shape=ellipse, {n(C_FE)}];
    p2 [label=<<B>P2 一覧・検索</B><BR/>{small("ReportList・絞り込み")}>, shape=ellipse, {n(C_FE)}];
    p3 [label=<<B>P3 入力・編集</B><BR/>{small("各画面 → draft（編集中の写し）<BR/>original と比べて変更・黄色表示<BR/>自動計算 calc.ts・判定 clinical.ts")}>, shape=ellipse, {n(C_FE)}];
    p4 [label=<<B>P4 保存</B><BR/>{small("必須チェック（患者ID・氏名・施行日）<BR/>患者 → レポートの順に保存")}>, shape=ellipse, {n(C_FE)}];
    p5 [label=<<B>P5 確定・照合</B><BR/>{small("確定前の確認（未入力・自動判定との差）<BR/>status・verified を draft に設定")}>, shape=ellipse, {n(C_FE)}];
    p6 [label=<<B>P6 帳票・集計</B><BR/>{small("ReportPrint・StatsScreen")}>, shape=ellipse, {n(C_FE)}];
    p7 [label=<<B>P7 マスタ管理</B><BR/>{small("マスタ・選択値マスタ（管理者）")}>, shape=ellipse, {n(C_FE)}];
    p8 [label=<<B>P8 監査ログ・変更履歴</B><BR/>{small("AuditDialog・ReportHistoryDialog")}>, shape=ellipse, {n(C_FE)}];
    ss [label=<<B>sessionStorage</B><BR/>{small("トークン・利用者（タブを閉じると消える）")}>, shape=cylinder, {n(C_LS)}];
    sa [label=<<B>StorageAdapter</B><BR/>{small("保存先の切替（config.js の storageLock）")}>, shape=component, {n(C_LS)}];
    ls [label=<<B>Local Storage（デモ・ブラウザ内）</B><BR/>{small("cath.patients・cath.reports・cath.masters<BR/>cath.optionMasters・cath.audit（2,000 件）")}>, shape=cylinder, {n(C_LS)}];
  }}

  subgraph cluster_be {{ label=<<B>BackEnd（Node.js・Express　/api）</B>>; style="rounded,filled"; fillcolor="#f4faf5"; color="#9fc8a8"; fontsize=13;
    b1 [label=<<B>B1 認証</B><BR/>{small("POST /auth/login<BR/>PBKDF2 照合・HMAC トークン発行<BR/>5 回失敗で 15 分ロック")}>, {n(C_BE)}];
    b2 [label=<<B>B2 権限・業務ルール</B><BR/>{small("authenticate → requirePermission<BR/>checkVersion（同時更新）<BR/>checkReportSave（確定ロック・履歴）<BR/>stampHistory（記録者）")}>, {n(C_BE)}];
    b3 [label=<<B>B3 読み書き</B><BR/>{small("patients / reports / masters / options<BR/>version を +1 して置換")}>, {n(C_BE)}];
    b4 [label=<<B>B4 監査</B><BR/>{small("audit()・auditDiff（変わった項目）")}>, {n(C_AUD)}];
    users [label=<<B>users.json</B><BR/>{small("利用者・役割・パスワードのハッシュ")}>, shape=note, {n(C_BE)}];
  }}

  subgraph cluster_db {{ label=<<B>MongoDB 7（cathreport）</B>>; style="rounded,filled"; fillcolor="#fbfdfb"; color="#4c9a5a"; fontsize=13;
    d1 [label=<<B>D1 patients</B>>, shape=cylinder, {n(C_DB)}];
    d2 [label=<<B>D2 cath_reports</B><BR/>{small("1 検査 ＝ 1 文書<BR/>9 セクション・画像（dataUrl）")}>, shape=cylinder, {n(C_DB)}];
    d3 [label=<<B>D3 masters</B>>, shape=cylinder, {n(C_DB)}];
    d4 [label=<<B>D4 option_categories</B><BR/>{small("＋ option_category_history")}>, shape=cylinder, {n(C_DB)}];
    d5 [label=<<B>D5 audit_log</B><BR/>{small("追記のみ")}>, shape=cylinder, {n(C_AUD)}];
  }}
  seed [label=<<B>sample-data/*.json</B><BR/>{small("起動時の初期投入（seed）")}>, shape=note, fillcolor="#fffde7", color="#c9b458"];

  {{rank=same; d1; d2; d3; d4; d5; seed;}}
  {{rank=same; user; printer; csvf;}}
  {{rank=same; p1; p2; p3; p6; p8;}}
  {{rank=same; ss; p5; p7;}}
  {{rank=same; p4; ls;}}
  {{rank=same; b1; b2; users;}}
  {{rank=same; b3; b4;}}

  user -> p1 [label="ID・パスワード"];
  p1 -> b1 [label="① 認証要求", color="#c9772e", fontcolor="#c9772e"];
  users -> b1 [style=dashed];
  b1 -> p1 [constraint=false, label="② トークン・役割", color="#c9772e", fontcolor="#c9772e"];
  p1 -> ss [label="保持"];
  user -> p2 [label="検索条件"];
  p2 -> sa [label="③ 一覧の取得"];
  user -> p3 [label="入力・選択"];
  p2 -> p3 [label="選んだレポート"];
  p3 -> p5 [label="確定・照合の操作"];
  p5 -> p4 [label="status・verified"];
  p3 -> p4 [label="④ draft（患者＋レポート）"];
  p4 -> sa [label="⑤ 保存（version 付き）"];
  sa -> ls [label="Local の場合"];
  sa -> b2 [label="⑥ HTTP/JSON＋Bearer トークン", color="#c9772e", fontcolor="#c9772e", penwidth=1.8];
  ss -> sa [style=dashed, label="トークン"];
  b2 -> b3 [label="⑦ 検査に合格"];
  b2 -> sa [constraint=false, label="400・403・409（エラー）", style=dashed, color="#c0392b", fontcolor="#c0392b"];
  b3 -> d1; b3 -> d2; b3 -> d3; b3 -> d4;
  b3 -> b4 [label="⑧ 変更前後"];
  b1 -> b4 [style=dashed, label="ログイン・失敗"];
  b4 -> d5 [label="記録"];
  b3 -> sa [constraint=false, label="⑨ 保存後の文書（新しい version）"];
  sa -> p3 [constraint=false, label="⑩ 再読込・表示"];
  p3 -> p6 [label="レポート"];
  p6 -> printer [constraint=false];
  user -> p7 [label="マスタの変更"];
  p7 -> sa;
  user -> p8 [label="検索条件"];
  p8 -> sa [label="GET /audit・/history"];
  p8 -> csvf [constraint=false, label="CSV 出力"];
  seed -> d1 [style=dashed]; seed -> d2 [style=dashed];
}}
'''

# =====================================================================
# 2. ワークフロー図（業務の流れ）
# =====================================================================
WF_MAIN = 'digraph G {\n' + HEAD + f'''  rankdir=TB; ranksep=0.32; nodesep=0.45;
  node [fontsize=11, width=2.3];

  start [label="開始", shape=circle, width=0.55, fixedsize=true, style=filled, fillcolor="#33515c", fontcolor=white, color="#33515c"];
  endn [label="終了", shape=doublecircle, width=0.5, fixedsize=true, style=filled, fillcolor="#33515c", fontcolor=white, color="#33515c"];

  subgraph cluster_a {{ label=<<B>1 ログイン</B>>; style="rounded,filled"; fillcolor="#fafafa"; color="#c0c8cc"; fontsize=13;
    start;
    a1 [label=<ログイン<BR/>{small("ID・パスワード")}>, {n(C_USER)}];
    a2 [label=<認証・役割の取得<BR/>{small("失敗 5 回で 15 分ロック<BR/>トークンは 480 分有効")}>, {n(C_BE)}];
  }}
  subgraph cluster_b {{ label=<<B>2 レポートを開く</B>>; style="rounded,filled"; fillcolor="#fafafa"; color="#c0c8cc"; fontsize=13;
    b1 [label=<一覧・検索<BR/>{small("施行日・患者・状態・未照合")}>, {n(C_USER)}];
    bq [label="既存の\\nレポート？", shape=diamond, style=filled, fillcolor="#ffffff", width=1.5, height=0.8, fixedsize=true];
    b2 [label=<新規作成<BR/>{small("患者を選ぶ／新しい患者")}>, {n(C_USER)}];
    b3 [label=<レポートを開く<BR/>{small("draft ＝ original")}>, {n(C_FE)}];
  }}
  subgraph cluster_c {{ label=<<B>3 入力（秘書・医師）</B>>; style="rounded,filled"; fillcolor="#fafafa"; color="#c0c8cc"; fontsize=13;
    c1 [label=<<B>患者情報入力</B><BR/>{small("患者 ID・氏名・属性")}>, {n(C_USER)}];
    c2 [label=<<B>カテ記録</B><BR/>{small("検査情報・採血・Hemodynamics")}>, {n(C_USER)}];
    c3 [label=<<B>CAG/LVG</B><BR/>{small("病変・グラフト・左室造影")}>, {n(C_USER)}];
    c4 [label=<<B>PCI</B><BR/>{small("基本＋病変・Device・J-PCI 等")}>, {n(C_USER)}];
    c5 [label=<<B>Pressure/IVUS・画像・PCPS</B>>, {n(C_USER)}];
    c6 [label=<変更あり：保存ボタンが赤<BR/>{small("自動計算・臨床の判定")}>, {n(C_FE)}];
  }}
  subgraph cluster_d {{ label=<<B>4 保存</B>>; style="rounded,filled"; fillcolor="#fafafa"; color="#c0c8cc"; fontsize=13;
    d1 [label=<保存<BR/>{small("必須：患者ID・氏名・施行日")}>, {n(C_USER)}];
    d2 [label=<サーバーの検査<BR/>{small("権限 → version →<BR/>確定ロック・登録履歴")}>, {n(C_BE)}];
    dq [label="合格？", shape=diamond, style=filled, fillcolor="#ffffff", width=1.2, height=0.7, fixedsize=true];
    d3 [label=<MongoDB に保存<BR/>{small("監査ログに変わった項目")}>, {n(C_DB)}];
    d4 [label=<エラー表示<BR/>{small("403 権限なし<BR/>409 他の端末で更新・確定済み")}>, fillcolor="#fdecea", color="#c0392b"];
  }}
  subgraph cluster_e {{ label=<<B>5 確定・照合（医師・管理者）</B>>; style="rounded,filled"; fillcolor="#fafafa"; color="#c0c8cc"; fontsize=13;
    e1 [label=<確定をクリック<BR/>{small("確定前の確認：未入力・<BR/>自動判定との違い（警告のみ）")}>, {n(C_USER)}];
    e2 [label=<照合<BR/>{small("未照合 → 照合済")}>, {n(C_USER)}];
    e3 [label=<保存して確定<BR/>{small("以後は全項目ロック")}>, {n(C_BE)}];
  }}
  subgraph cluster_f {{ label=<<B>6 出力・事後の入力</B>>; style="rounded,filled"; fillcolor="#fafafa"; color="#c0c8cc"; fontsize=13;
    f1 [label=<検査報告書の印刷<BR/>{small("A4")}>, {n(C_USER)}];
    f2 [label=<カンファレンス・MACE<BR/>Restudy・集計>, {n(C_USER)}];
    f3 [label=<修正が必要なとき<BR/>{small("確定解除 → 入力中に戻す")}>, {n(C_USER)}];
    endn;
  }}
  {{rank=same; start; b1; c1; d1; e1; f1;}}

  start -> a1 -> a2;
  a2 -> b1 [constraint=false];
  b1 -> bq;
  bq -> b3 [label="はい"];
  bq -> b2 [label="いいえ"];
  b2 -> b3;
  b3 -> c1 [constraint=false];
  c1 -> c2 -> c3 -> c4 -> c5 -> c6;
  c6 -> d1 [constraint=false];
  d1 -> d2 -> dq;
  dq -> d3 [label="はい"];
  dq -> d4 [label="いいえ"];
  d4 -> c6 [constraint=false, style=dashed, label="直して再保存"];
  d3 -> e1 [constraint=false];
  e1 -> e2 -> e3;
  e3 -> f1 [constraint=false];
  f1 -> f2 -> f3 [style=dashed];
  f2 -> endn;
  f3 -> c6 [constraint=false, style=dashed, color="#8a63b0", fontcolor="#8a63b0", label="再編集"];
}}
'''

WF_STATE = 'digraph G {\n' + HEAD + f'''  rankdir=LR; ranksep=0.9; nodesep=0.5;
  s0 [label="", shape=point, width=0.18, color="#33515c"];
  s1 [label=<<B>入力中</B><BR/>{small("編集できる（閲覧のみの役割を除く）")}>, {n(C_FE)}, penwidth=1.6];
  s2 [label=<<B>確定</B><BR/>{small("全項目ロック<BR/>状態・照合・登録者のみ変更可")}>, fillcolor="#e8f4ea", color="#4c9a5a", penwidth=1.6];
  s0 -> s1 [label="新規作成"];
  s1 -> s2 [label="確定（医師・管理者）\\n確定前の確認 → 保存"];
  s2 -> s1 [label="確定解除（医師・管理者）\\n→ 保存"];
  s1 -> s1 [label="保存（秘書・医師・管理者）"];
  v1 [label=<<B>未照合</B>>, fillcolor="#fdecea", color="#c0392b"];
  v2 [label=<<B>照合済</B>>, fillcolor="#e8f4ea", color="#4c9a5a"];
  v1 -> v2 [label="照合（医師・管理者）"];
  v2 -> v1 [label="解除"];
}}
'''

WF_GUARD = 'digraph G {\n' + HEAD + f'''  rankdir=LR; ranksep=0.45; nodesep=0.3;
  g1 [label=<別の画面・レポートへ移る<BR/>{small("新規作成・保存先の切替も同じ")}>, {n(C_USER)}];
  gq [label="未保存の\\n変更？", shape=diamond, style=filled, fillcolor="white", width=1.1, height=0.75, fixedsize=true];
  g2 [label=<<B>確認ダイアログ</B><BR/>{small("変更が有ります。修正を取消して<BR/>画面を移動しますか？")}>, fillcolor="#fff7d6", color="#c9a227"];
  g3 [label=<<B>取消</B><BR/>{small("draft を original に戻して移動<BR/>（新規は破棄）")}>, fillcolor="#fdecea", color="#c0392b"];
  g4 [label=<<B>キャンセル</B><BR/>{small("移動しない<BR/>変更した欄を黄色で表示")}>, {n(C_FE)}];
  g5 [label="移動する", {n(C_FE)}];
  g1 -> gq; gq -> g5 [label="いいえ"]; gq -> g2 [label="はい"];
  g2 -> g3; g2 -> g4; g3 -> g5;
}}
'''

# =====================================================================
# 3. アプリ構成図（FrontEnd・BackEnd）
# =====================================================================
ARCH = 'digraph G {\n' + HEAD + f'''  rankdir=TB; ranksep=0.42; nodesep=0.3;
  node [fontsize=10.5];

  user [label=<<B>利用者</B><BR/>{small("Web ブラウザ")}>, shape=box, style="filled,bold", {n(C_USER)}, penwidth=1.8];

  subgraph cluster_fe {{ label=<<B>FrontEnd　frontend/src（React 18 ＋ TypeScript 5 ＋ Vite 5・SPA）</B>>; style="rounded,filled"; fillcolor="#f5f9fd"; color="#5b8cc0"; fontsize=13;
    subgraph cluster_f1 {{ label=<<B>画面層</B>>; style="rounded,filled"; fillcolor="#ffffff"; color="#b8cde4";
      main [label=<<B>main.tsx・App.tsx</B><BR/>{small("起動・画面の切替・確認ダイアログ")}>, {n(C_FE)}];
      layout [label=<<B>components/layout</B><BR/>{small("TopBar・SideNav・PatientHeader<BR/>ScreenFrame")}>, {n(C_FE)}];
      screens [label=<<B>screens/（12 画面）</B><BR/>{small("一覧・患者情報入力・カテ記録・CAG/LVG<BR/>PCI（基本＋9 タブ）・Pressure/IVUS・画像<BR/>PCPS・カンファレンス・MACE・Restudy・集計")}>, {n(C_FE)}];
      dialogs [label=<<B>components/dialogs・print・auth</B><BR/>{small("新規作成・マスタ・選択値マスタ・設定<BR/>監査ログ・変更履歴・検査報告書・ログイン")}>, {n(C_FE)}];
      ui [label=<<B>components/common/ui.tsx</B><BR/>{small("Panel・Tabs・Btn・Modal・Toast")}>, {n(C_FE)}];
    }}
    subgraph cluster_f2 {{ label=<<B>状態・フォーム層</B>>; style="rounded,filled"; fillcolor="#ffffff"; color="#b8cde4";
      app [label=<<B>state/AppContext</B><BR/>{small("draft・original・isDirty・guard<BR/>save・openReport・newReport<BR/>login・can（権限）")}>, fillcolor="#d7e7f7", color="#5b8cc0", penwidth=1.6];
      form [label=<<B>form/</B><BR/>{small("FormContext（パス指定の入力部品）<BR/>fields・repeat（繰り返し項目）<BR/>OptionsContext（選択値）")}>, {n(C_FE)}];
      i18n [label=<<B>i18n/</B><BR/>{small("日本語・en・zh-CN")}>, {n(C_FE)}];
    }}
    subgraph cluster_f3 {{ label=<<B>ドメイン層</B>>; style="rounded,filled"; fillcolor="#ffffff"; color="#b8cde4";
      model [label=<<B>types/・model/</B><BR/>{small("model.ts（型）・defaults（既定値・LIST_MAX）<BR/>ownership（主画面）・optionMaster")}>, {n(C_FE)}];
      utils [label=<<B>utils/</B><BR/>{small("calc（BSA・EF 等）・clinical（臨床の判定）<BR/>date・id・path")}>, {n(C_FE)}];
      fauth [label=<<B>auth/・audit/</B><BR/>{small("session・permissions・localAuth<BR/>diff・labels")}>, {n(C_FE)}];
    }}
    subgraph cluster_f4 {{ label=<<B>保存層</B>>; style="rounded,filled"; fillcolor="#ffffff"; color="#b8cde4";
      sa [label=<<B>storage/StorageAdapter</B><BR/>{small("共通のインターフェース")}>, shape=component, {n(C_LS)}];
      lsa [label=<<B>LocalStorageAdapter</B><BR/>{small("デモ・ブラウザ内")}>, {n(C_LS)}];
      rsa [label=<<B>RemoteStorageAdapter</B><BR/>{small("fetch・JSON・Bearer トークン")}>, {n(C_LS)}];
    }}
    cfg [label=<<B>config.js</B><BR/>{small("storageLock・remoteUrl<BR/>（ビルドせずに変更）")}>, shape=note, fillcolor="#fffde7", color="#c9b458"];
    ls [label=<<B>Local Storage</B><BR/>{small("cath.*")}>, shape=cylinder, {n(C_LS)}];
  }}

  subgraph cluster_be {{ label=<<B>BackEnd　backend-node/src（Node.js ＋ Express 4 ＋ MongoDB Driver 6）</B>>; style="rounded,filled"; fillcolor="#f4faf5"; color="#4c9a5a"; fontsize=13;
    server [label=<<B>server.ts</B><BR/>{small("起動：利用者読込 → DB 接続 → seed<BR/>HTTP／HTTPS（TLS）待ち受け")}>, {n(C_BE)}];
    pipe [shape=plain, style="", label=<<TABLE BORDER="1" COLOR="#4c9a5a" CELLBORDER="1" CELLSPACING="6" STYLE="rounded" BGCOLOR="#ffffff"><TR><TD COLSPAN="9" BORDER="0"><B>/api の処理の順</B></TD></TR><TR><TD PORT="cors" BGCOLOR="#eaf3ec" STYLE="rounded" CELLPADDING="5"><B>cors</B><BR/><FONT POINT-SIZE="8.5" COLOR="#444455">接続元の制限</FONT></TD><TD BORDER="0"><FONT POINT-SIZE="14" COLOR="#5d7b86">→</FONT></TD><TD PORT="json" BGCOLOR="#eaf3ec" STYLE="rounded" CELLPADDING="5"><B>express.json</B><BR/><FONT POINT-SIZE="8.5" COLOR="#444455">JSON 解析・上限 20mb</FONT></TD><TD BORDER="0"><FONT POINT-SIZE="14" COLOR="#5d7b86">→</FONT></TD><TD PORT="authn" BGCOLOR="#eaf3ec" STYLE="rounded" CELLPADDING="5"><B>authenticate</B><BR/><FONT POINT-SIZE="8.5" COLOR="#444455">トークンの検証</FONT></TD><TD BORDER="0"><FONT POINT-SIZE="14" COLOR="#5d7b86">→</FONT></TD><TD PORT="authapi" BGCOLOR="#eaf3ec" STYLE="rounded" CELLPADDING="5"><B>auth.ts（authApi）</B><BR/><FONT POINT-SIZE="8.5" COLOR="#444455">/auth/login・me・logout<BR/>/audit（管理者）</FONT></TD><TD BORDER="0"><FONT POINT-SIZE="14" COLOR="#5d7b86">→</FONT></TD><TD PORT="api" BGCOLOR="#eaf3ec" STYLE="rounded" CELLPADDING="5"><B>routes/api.ts</B><BR/><FONT POINT-SIZE="8.5" COLOR="#444455">patients・reports・history<BR/>masters・options・admin/seed</FONT></TD></TR></TABLE>>];
    subgraph cluster_lg {{ label=<<B>ルール・共通</B>>; style="rounded,filled"; fillcolor="#ffffff"; color="#b6d6bd";
      rules [label=<<B>rules.ts</B><BR/>{small("requirePermission・checkVersion<BR/>checkReportSave・stampHistory")}>, {n(C_BE)}];
      sec [label=<<B>security.ts</B><BR/>{small("役割×権限・PBKDF2・HMAC トークン")}>, {n(C_BE)}];
      opt [label=<<B>options.ts</B><BR/>{small("選択値の入力チェック・変更の要約")}>, {n(C_BE)}];
      adiff [label=<<B>auditDiff.ts</B><BR/>{small("変わった項目の一覧")}>, {n(C_AUD)}];
      conf [label=<<B>config.ts</B><BR/>{small("環境変数（PORT・MONGODB_URI・<BR/>AUTH_SECRET・TLS_* など）")}>, {n(C_BE)}];
    }}
    dbts [label=<<B>db.ts・seed.ts</B><BR/>{small("接続・索引・初期データ")}>, {n(C_BE)}];
    users [label=<<B>users.json</B>>, shape=note, {n(C_BE)}];
  }}

  {{rank=same; main; cfg;}}
  {{rank=same; layout; screens; dialogs;}}
  {{rank=same; form; app; i18n; ui;}}
  {{rank=same; model; utils; fauth;}}
  {{rank=same; lsa; rsa; ls;}}
  {{rank=same; rules; sec; opt; adiff; conf; users;}}
  mongo [label=<<B>MongoDB 7</B><BR/>{small("patients・cath_reports・masters<BR/>option_categories・option_category_history<BR/>audit_log")}>, shape=cylinder, {n(C_DB)}, penwidth=1.8];

  user -> main [label="操作"];
  main -> layout; main -> screens; main -> dialogs;
  screens -> ui [style=dotted, arrowhead=none];
  screens -> form; dialogs -> app; layout -> app;
  form -> app [label="値の読み書き"];
  form -> i18n [style=dotted, arrowhead=none];
  app -> model; app -> utils; app -> fauth;
  model -> sa [style=invis]; app -> sa [label="読込・保存"];
  sa -> lsa [arrowhead=empty, style=dashed];
  sa -> rsa [arrowhead=empty, style=dashed];
  cfg -> sa [style=dashed, label="保存先"];
  lsa -> ls;
  rsa -> pipe:cors [label="HTTP(S)/JSON\\n/api/*", color="#c9772e", fontcolor="#c9772e", penwidth=2.2];
  server -> pipe [style=dotted, arrowhead=none];
  pipe:api -> rules; pipe:api -> opt; pipe:api -> adiff;
  pipe:authapi -> sec; pipe:authn -> sec; rules -> sec [style=dotted];
  pipe:authapi -> users [style=dashed];
  pipe:api -> dbts; pipe:authapi -> dbts [label="監査"];
  dbts -> mongo [label="MongoDB Driver"];
  conf -> server [style=dotted, arrowhead=none, constraint=false];
  lsa -> server [style=invis]; ls -> users [style=invis];
}}
'''


def render(name, dot):
    p = OUT / f'{name}.dot'
    p.write_text(dot, encoding='utf-8')
    subprocess.run(['dot', '-Tsvg', '-o', str(OUT / f'{name}.svg'), str(p)], check=True)
    svg = (OUT / f'{name}.svg').read_text(encoding='utf-8')
    return svg[svg.index('<svg'):]


CSS = f'''
@page {{ size: A3 landscape; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; font-family: "{F}", sans-serif; color: #22343c; }}
.page {{ width: 420mm; height: 297mm; padding: 11mm 13mm 9mm; display: flex; flex-direction: column; overflow: hidden; }}
.hd {{ display: flex; align-items: flex-end; justify-content: space-between; border-bottom: 2.5px solid #1f3b57; padding-bottom: 2.5mm; margin-bottom: 4mm; }}
.hd h1 {{ margin: 0; font-size: 22pt; color: #1f3b57; letter-spacing: .04em; }}
.hd .sub {{ font-size: 10.5pt; color: #4a5d66; margin-top: 1mm; }}
.hd .meta {{ text-align: right; font-size: 9pt; color: #5c6e76; line-height: 1.5; }}
.body {{ flex: 1; min-height: 0; display: flex; gap: 5mm; }}
.fig {{ flex: 1; min-height: 0; min-width: 0; display: flex; align-items: center; justify-content: center; }}
.fig svg {{ width: 100%; height: 100%; }}
.side {{ width: 88mm; flex: none; font-size: 9pt; line-height: 1.55; display: flex; flex-direction: column; gap: 4mm; }}
.box {{ border: 1px solid #c5d1d6; border-radius: 2mm; padding: 3mm 3.5mm; background: #fbfcfd; }}
.box h3 {{ margin: 0 0 1.5mm; font-size: 10.5pt; color: #1f3b57; }}
.box ol, .box ul {{ margin: 0; padding-left: 5mm; }}
.box li {{ margin: .4mm 0; }}
.lg {{ display: flex; flex-wrap: wrap; gap: 1.5mm 4mm; }}
.lg span {{ display: inline-flex; align-items: center; gap: 1.5mm; }}
.sw {{ display: inline-block; width: 7mm; height: 4mm; border: 1.3px solid; border-radius: 1mm; }}
.ln {{ display: inline-block; width: 9mm; border-top: 2px solid; }}
.ft {{ margin-top: 3mm; font-size: 8pt; color: #7a8a91; display: flex; justify-content: space-between; }}
.grid2 {{ flex: 1; min-height: 0; display: grid; grid-template-rows: 1.55fr 1fr; gap: 4mm; }}
.row2 {{ min-height: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }}
.panel {{ min-height: 0; border: 1px solid #c5d1d6; border-radius: 2mm; padding: 2mm 3mm; display: flex; flex-direction: column; }}
.panel h2 {{ margin: 0 0 1mm; font-size: 11.5pt; color: #1f3b57; }}
.panel .fig {{ flex: 1; }}
'''

def sw(fill_col, label):
    return f'<span><i class="sw" style="background:{fill_col[0]};border-color:{fill_col[1]}"></i>{label}</span>'

def ln(color, label, dash=False):
    st = 'dashed' if dash else 'solid'
    return f'<span><i class="ln" style="border-top:2px {st} {color}"></i>{label}</span>'

def page(title, sub, body, docno):
    return f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}</style></head><body>
<div class="page">
  <div class="hd"><div><h1>{title}</h1><div class="sub">{sub}</div></div>
    <div class="meta">心カテーテルレポートシステム（cate-report）<br>{docno}　作成日 {DATE}<br>ソース：cathreport（frontend/src・backend-node/src）</div></div>
  {body}
  <div class="ft"><span>図はソースコードにもとづいて作成（Graphviz）。外部システム連携・DICOM は範囲外。</span><span>A3 横</span></div>
</div></body></html>'''


def to_pdf(name, htmltext):
    hp = OUT / f'{name}.html'
    hp.write_text(htmltext, encoding='utf-8')
    pdf = OUT / f'{name}.pdf'
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                    f'--print-to-pdf={pdf}', hp.as_uri()], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    return pdf


# ---- 1 データフロー図
svg = render('dfd', DFD)
side = f'''<div class="side">
  <div class="box"><h3>凡例</h3><div class="lg">
    {sw(C_USER,'外部（利用者・出力）')}{sw(C_FE,'FrontEnd の処理')}{sw(C_BE,'BackEnd の処理')}
    {sw(C_LS,'ブラウザ内の保存')}{sw(C_DB,'MongoDB')}{sw(C_AUD,'監査')}
    {ln('#c9772e','HTTP 通信')}{ln('#c0392b','エラーの返却',True)}{ln('#5d7b86','データの流れ')}</div></div>
  <div class="box"><h3>保存の流れ（①〜⑩）</h3><ol>
    <li>ID・パスワードを送り、認証を受ける</li>
    <li>トークン（480 分）と役割を受け取り、sessionStorage に保持</li>
    <li>一覧を取得し、レポートを選ぶ</li>
    <li>画面の入力は draft（編集中の写し）に入る。保存までは DB は変わらない</li>
    <li>保存：必須項目を確認し、患者 → レポートの順に送る</li>
    <li>Remote DB の場合は /api へ HTTP/JSON（トークン付き）</li>
    <li>サーバーで権限 → version の照合 → 確定ロック・履歴の順に検査</li>
    <li>保存前後の差（変わった項目）を audit_log に追記</li>
    <li>新しい version の文書を返す</li>
    <li>画面は返された内容で draft・original を置き換える</li></ol></div>
  <div class="box"><h3>ポイント</h3><ul>
    <li>保存先は StorageAdapter で切替（Local Storage／Remote DB）。本番は config.js で Remote に固定</li>
    <li>同時更新は version で検知し、409 を返す</li>
    <li>確定済みレポートは、状態・照合・登録者以外を変更できない</li>
    <li>監査ログは追記のみ（更新・削除の API は無い）</li>
    <li>患者とレポートは別々に保存（1 つのトランザクションではない）</li></ul></div>
</div>'''
body = f'<div class="body"><div class="fig">{svg}</div>{side}</div>'
p1 = to_pdf('データフロー図_A3', page('データフロー図', '利用者の入力が画面・サーバーを経て MongoDB に保存され、監査ログ・帳票に至るまでのデータの流れ', body, 'DF-01'))

# ---- 2 ワークフロー図
s_main = render('wf_main', WF_MAIN)
s_state = render('wf_state', WF_STATE)
s_guard = render('wf_guard', WF_GUARD)
legend = f'''<div class="box" style="margin-top:0"><div class="lg">
  {sw(C_USER,'利用者の操作')}{sw(C_FE,'画面（FrontEnd）の処理')}{sw(C_BE,'サーバー（BackEnd）の処理')}{sw(C_DB,'DB への保存')}
  <span><b>役割：</b>管理者＝全操作／医師＝入力・確定・照合・レポート削除／秘書＝入力・保存／閲覧＝見るだけ</span></div></div>'''
body = f'''<div class="grid2">
  <div class="panel"><h2>A．カテレポートの業務の流れ</h2><div class="fig">{s_main}</div>{legend}</div>
  <div class="row2">
    <div class="panel"><h2>B．レポートの状態（確定・照合）</h2><div class="fig">{s_state}</div>
      <div style="font-size:8.5pt;color:#4a5d66">確定・照合の変更は draft に入り、「保存」で確定する。サーバーも権限（confirm・verify）を検査する。</div></div>
    <div class="panel"><h2>C．未保存のまま画面を移るとき</h2><div class="fig">{s_guard}</div>
      <div style="font-size:8.5pt;color:#4a5d66">確認から直接保存するボタンは無い。保存する場合は「キャンセル」で留まり、保存ボタンを押す。</div></div>
  </div></div>'''
p2 = to_pdf('ワークフロー図_A3', page('ワークフロー図', 'ログインから入力・保存・確定・照合・帳票までの業務の流れと、レポートの状態の遷移', body, 'WF-01'))

# ---- 3 アプリ構成図
svg = render('arch', ARCH)
side = f'''<div class="side">
  <div class="box"><h3>凡例</h3><div class="lg">
    {sw(C_USER,'利用者')}{sw(C_FE,'FrontEnd のモジュール')}{sw(C_LS,'保存層・ブラウザ内')}
    {sw(C_BE,'BackEnd のモジュール')}{sw(C_DB,'MongoDB')}{sw(C_AUD,'監査')}
    {ln('#c9772e','HTTP(S)/JSON')}{ln('#5d7b86','呼び出し')}{ln('#5d7b86','実装・設定',True)}</div></div>
  <div class="box"><h3>FrontEnd</h3><ul>
    <li>React 18・TypeScript 5・Vite 5 の SPA（ビルドした静的ファイル＋config.js を配置）</li>
    <li>AppContext が編集中の写し（draft）と保存済み（original）を持ち、変更の判定・遷移の確認・保存を行う</li>
    <li>入力部品はパス（例 report.pci.basic.x）で値を読み書き</li>
    <li>保存先は StorageAdapter で切替。Local Storage 版はデモ用（ブラウザ内で認証・監査）</li>
    <li>画面の権限制御は表示のため。最終の判断はサーバー</li></ul></div>
  <div class="box"><h3>BackEnd</h3><ul>
    <li>Node.js＋Express 4。/api の処理は cors → json → authenticate → authApi → api の順</li>
    <li>権限は 9 種×4 役割（security.ts）。業務ルールは rules.ts</li>
    <li>MongoDB 7 に 6 コレクション。起動時に索引と初期データ</li>
    <li>設定は環境変数（config.ts）。TLS の証明書を指定すると HTTPS</li></ul></div>
  <div class="box"><h3>規模</h3><ul>
    <li>FrontEnd 約 80 ファイル・画面 12・ダイアログ 6</li>
    <li>BackEnd 10 ファイル・API 約 20</li>
    <li>自動テスト：画面 54 件・サーバー 18 件</li></ul></div>
</div>'''
body = f'<div class="body"><div class="fig">{svg}</div>{side}</div>'
p3 = to_pdf('アプリ構成図_A3', page('アプリ構成図（FrontEnd・BackEnd）', 'FrontEnd（React SPA）と BackEnd（Node.js・Express）のモジュール構成と、MongoDB までの呼び出しの関係', body, 'AR-01'))
print(p1, p2, p3)
