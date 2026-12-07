from common import page, to_pdf

CSS = '''
.g { height: 100%; display: grid; grid-template-columns: 62mm 8mm 1.45fr 8mm 1fr 8mm 62mm; }
.colh { font-size: 11pt; font-weight: 700; color: #fff; border-radius: 1.5mm; padding: 1.2mm 3mm; margin-bottom: 2mm; }
.col { display: flex; flex-direction: column; gap: 2.2mm; min-height: 0; }
.term { border-left: 4px solid #c9a227; }
.fe { border: 2px solid #1565c0; border-radius: 3mm; background: #f4f8fd; padding: 2.5mm; display: flex; flex-direction: column; gap: 2mm; }
.grp { border: 1px solid #9db8d6; background: #fff; border-radius: 2mm; padding: 1.6mm 2.4mm; }
.grp h4 { margin: 0 0 .6mm; font-size: 9.8pt; color: #1565c0; }
.grp p { margin: 0; font-size: 8.6pt; line-height: 1.45; }
.grp p b { color: #1f3b57; }
.be { border: 2px solid #2e7d32; border-radius: 3mm; background: #f3faf4; padding: 2.5mm; display: flex; flex-direction: column; gap: 2mm; }
.gd { border: 1px solid #a9cfb2; background: #fff; border-radius: 2mm; padding: 1.6mm 2.4mm; }
.gd h4 { margin: 0 0 .5mm; font-size: 9.8pt; color: #2e6b3a; }
.gd p { margin: 0; font-size: 8.5pt; line-height: 1.45; }
.db { border: 2px solid #4c9a5a; border-radius: 50% / 9%; background: #eaf3ec; padding: 6mm 3mm 4mm; text-align: center; }
.db b { font-size: 13pt; color: #2e6b3a; } .db p { font-size: 10pt; margin: .8mm 0 0; line-height: 1.45; }
.arrow { flex-direction: column; font-size: 7.8pt; gap: 1mm; text-align: center; line-height: 1.25; }
.arrow b { font-size: 20pt; color: #c9772e; }
.ttl { font-size: 11.5pt; font-weight: 700; text-align: center; }
.ttl small { display: block; font-size: 8pt; color: #4a5d66; font-weight: 400; }

.grp, .gd { flex: 1; display: flex; flex-direction: column; justify-content: center; }
.grp p, .gd p { font-size: 11pt !important; line-height: 1.6; }
.grp h4, .gd h4 { font-size: 12.5pt !important; margin-bottom: 1mm !important; }
.col > .box { flex: 1; display: flex; flex-direction: column; justify-content: center; }
.col > .box p { font-size: 10.4pt; line-height: 1.6; } .col > .box h4 { font-size: 11.8pt; }
.db { flex: 1.3; display: flex; flex-direction: column; justify-content: center; }
.ttl { font-size: 13pt; }
'''

body = '''<div class="g">
<div class="col"><div class="colh" style="background:#a07d10">院内の端末（どこから使うか）</div>
  <div class="box term"><h4>カテ室</h4><p>手技直後に手技の記録・血行動態・所見・PCI を入力</p></div>
  <div class="box term"><h4>病棟・医局</h4><p>採血・危険因子・所見の仕上げ、確定・照合、検査報告書の印刷</p></div>
  <div class="box term"><h4>外来</h4><p>経過観察（MACE）、過去の検査・カテ履歴の参照</p></div>
  <div class="box term"><h4>カンファレンス室</h4><p>ハートチームでの検討、他検査・方針の記録</p></div>
  <div class="box term"><h4>医療情報・管理部門</h4><p>利用者・マスタの管理、監査ログの点検、集計</p></div>
  <div class="box" style="background:#fffdf3"><h4>必要なもの</h4><p>Web ブラウザだけ（ソフトの配布は不要）。ID・パスワードでログイン。表示は日本語・英語・中国語を切替</p></div>
</div>
<div class="arrow"><b>⇄</b>ブラ<br>ウザ</div>

<div class="fe"><div class="ttl" style="color:#1565c0">画面（FrontEnd）＝ 現場が触る部分<small>React で作った Web アプリ。画面の役割を臨床の流れで分けて表示</small></div>
  <div class="grp"><h4>① 検査を探す・始める</h4><p><b>一覧</b>（施行日・患者・状態・未照合で絞込）、<b>新規作成</b>、<b>カテ履歴</b>（同じ患者の過去の検査へ移動）</p></div>
  <div class="grp"><h4>② 患者と検査の基本</h4><p><b>患者情報入力</b>（基本情報・感染症・アレルギー・病歴総括）、<b>カテ記録</b>（適応・手技・採血・危険因子・血行動態・合併症・転帰）</p></div>
  <div class="grp"><h4>③ 造影と治療</h4><p><b>CAG/LVG</b>（セグメント所見・側副血行・グラフト・SYNTAX 等・左室造影）、<b>PCI</b>（基本＋病変形態・Device・Bif/CTO・Complication・J-PCI・出血/血栓リスク・AMI・検索用・参考資料）</p></div>
  <div class="grp"><h4>④ 生理学的評価・画像・補助循環</h4><p><b>Pressure/IVUS</b>（FFR 等・IVUS）、<b>画像</b>（シネ・心電図・IVUS・X-P）、<b>PCPS</b></p></div>
  <div class="grp"><h4>⑤ 検討と経過</h4><p><b>カンファレンス</b>（シンチ・MDCT・UCG・負荷心電図・退院処方）、<b>MACE</b>、<b>Restudy</b></p></div>
  <div class="grp"><h4>⑥ 出力と管理</h4><p><b>検査報告書</b>（A4）、<b>集計</b>、<b>変更履歴</b>（このレポートの、だれがいつ何を変えたか）、管理者向けに<b>マスタ・選択値マスタ・監査ログ</b></p></div>
  <div class="grp" style="border-color:#c9772e;background:#fffaf3"><h4 style="color:#8a4f15">入力を助けるしくみ</h4><p>自動計算・自動判定、異常値のピンク表示、変更があると保存ボタンが赤（移動の確認で「キャンセル」すると変更欄を黄色表示）、保存前に画面を移ると確認、確定前の確認、前回・過去からのコピー、画面間で同じ項目を共有（二度入力しない）</p></div>
</div>
<div class="arrow"><b>⇄</b>HTTP(S)<br>JSON</div>

<div class="be"><div class="ttl" style="color:#2e6b3a">サーバー（BackEnd）＝ 記録を守る部分<small>Node.js。画面からの保存をすべて検査してから記録</small></div>
  <div class="gd"><h4>本人確認</h4><p>ID・パスワード（ハッシュで保管）。5 回失敗で 15 分ロック。ログインは 480 分有効</p></div>
  <div class="gd"><h4>役割による制限</h4><p>管理者・医師・秘書・閲覧の 4 役割 × 9 権限。画面の表示に関係なく、サーバーが最終判断</p></div>
  <div class="gd"><h4>確定ロック</h4><p>確定済みは内容を変更できない。登録履歴は追加のみ</p></div>
  <div class="gd"><h4>同時編集の検知</h4><p>他の端末が先に保存していたら保存しない（上書き事故を防ぐ）</p></div>
  <div class="gd"><h4>監査ログ</h4><p>ログイン・閲覧・登録・更新・削除と、変わった項目の前後を記録（追記のみ）</p></div>
  <div class="gd"><h4>入力の検査</h4><p>必要な項目の有無・対象の患者が登録済みか・データの大きさ（20MB まで）</p></div>
</div>
<div class="arrow"><b>⇄</b></div>

<div class="col"><div class="colh" style="background:#2e6b3a">記録の保管</div>
  <div class="db"><b>データベース</b><br><span style="font-size:8.4pt">MongoDB</span>
    <p>患者・カテレポート・マスタ・選択値マスタ・監査ログ<br>1 回の検査 ＝ 1 件の記録</p></div>
  <div class="box"><h4>バックアップ</h4><p>バックアップのスクリプトあり（tools/backup/mongo_backup.sh）。頻度・保管先・復元の確認は施設で決める</p></div>
  <div class="box"><h4>利用者の定義</h4><p>users.json（利用者・役割）。追加・無効化は管理者が行う。利用者管理の画面は無い</p></div>
  <div class="box" style="background:#fff5f5;border-color:#e0a0a0"><h4>本番運用の注意</h4><p>保存先をサーバーに固定（config.js）し、端末に患者情報を残さない。秘密鍵・HTTPS の設定、サンプル利用者の差し替え</p></div>
  <div class="box" style="border-style:dashed"><h4 style="color:#607d8b">デモ版</h4><p>サーバー無しでブラウザ内に保存。操作の練習・説明用（実データは入れない）</p></div>
</div>
</div>'''

html = page('アプリの構成図（FrontEnd・BackEnd）', '現場の端末から、画面（入力と表示）とサーバー（記録を守る）を通って、データベースに保管されるまで', 'CL-AR', body,
            '院内ネットワークでの利用を想定して描いた構成（実際の配置は施設で決める）。HTTPS は証明書を設定した場合。', CSS)
print(to_pdf('03_アプリ構成図_医療現場', html))
