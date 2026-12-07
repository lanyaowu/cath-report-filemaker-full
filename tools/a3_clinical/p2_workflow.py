from common import page, to_pdf

CSS = '''
.wrap { height: 100%; display: grid; grid-template-rows: 1fr auto; gap: 3mm; }
.sw { display: grid; grid-template-columns: 30mm repeat(6, 1fr); grid-template-rows: auto repeat(4, 1fr); gap: 1.5mm; min-height: 0; }
.ph { background: #7a2e3a; color: #fff; border-radius: 1.5mm; padding: 1.3mm 2mm; font-size: 10pt; font-weight: 700; position: relative; }
.ph small { display: block; font-size: 7.8pt; font-weight: 400; opacity: .9; }
.ph:not(.last)::after { content: "▶"; position: absolute; right: -2.6mm; top: 50%; transform: translateY(-50%); color: #7a2e3a; font-size: 9pt; z-index: 2; }
.lane { border-radius: 1.5mm; padding: 2mm; color: #fff; font-weight: 700; font-size: 13pt; display: flex; flex-direction: column; justify-content: center; }
.lane small { font-size: 8.4pt; font-weight: 400; opacity: .95; margin-top: .8mm; line-height: 1.35; }
.c { border: 1px solid #d5dde0; border-radius: 1.5mm; padding: 2mm 2.2mm; font-size: 10pt; line-height: 1.5; background: #fff; }
.c.e { background: #fafbfc; border-style: dashed; color: #9aa6ab; }
.c ul { margin: 0; padding-left: 3.8mm; } .c li { margin: .6mm 0; }
.c .s { color: #1f5f9e; font-weight: 700; }
.c.key { border: 1.6px solid #c62828; background: #fff7f7; }
.r1 { background: #f4f8fd; } .r2 { background: #f2faf8; } .r3 { background: #faf6f3; } .r4 { background: #f5f7f8; }
.bottom { display: grid; grid-template-columns: 1.15fr 1fr 1fr; gap: 3mm; }
.st { display: flex; align-items: center; gap: 2mm; flex-wrap: wrap; font-size: 8.4pt; margin-top: 1mm; }
.st .n { border: 1.5px solid; border-radius: 2mm; padding: .8mm 2.5mm; font-weight: 700; }
'''

phases = [('検査前', '入院・準備'), ('検査当日', 'カテ室'), ('検査直後', '病棟に戻って'), ('記録の確定', '当日〜数日'), ('退院・検討', 'カンファレンス'), ('経過観察', '外来・再検')]
ph_html = '<div></div>' + ''.join(f'<div class="ph{" last" if i == 5 else ""}">{a}<small>{b}</small></div>' for i, (a, b) in enumerate(phases))

lanes = [
    ('dr', '#1565c0', '医師', '術者・主治医<br>（役割：医師）', 'r1', [
        '<ul><li>検査の適応・目的を決める</li><li>過去の CAG・PCI を<span class="s">一覧／カテ履歴</span>で確認</li></ul>',
        '<ul><li>手技を行い所見を判断</li><li>病変・Device・結果・合併症を確認（自分で入力も可）</li><li>AMI は発症〜Device の時刻</li></ul>',
        '<ul><li><span class="s">CAG/LVG</span> の所見・スコア</li><li><span class="s">PCI</span> の成否・TIMI・HBR・DAPT 期間</li><li>結論・今後の方針</li></ul>',
        '<ul><li><b>確定前の確認</b>を見て不足を補う</li><li><b>確定</b>・<b>照合</b></li><li><span class="s">検査報告書</span>を出して主治医・紹介医へ</li></ul>',
        '<ul><li>ハートチームで方針を検討</li><li>退院処方・予後を確認</li></ul>',
        '<ul><li>フォロー時の評価</li><li>再狭窄・TLR の判断</li></ul>']),
    ('sec', '#00897b', '入力担当', '医療秘書・クラーク等<br>（役割：秘書）', 'r2', [
        '<ul><li><span class="s">新規作成</span>（患者を選ぶ／新しい患者）</li><li><span class="s">患者情報入力</span>：基本情報・感染症・病歴総括</li><li><span class="s">カテ記録</span>：採血・身長体重・危険因子（<b>前回からコピー</b>も可）</li></ul>',
        '<ul><li>カテ室の記録用紙・ポリグラフの値を<span class="s">カテ記録</span>へ転記：術者・アプローチ・造影剤・透視時間・線量・時刻・血行動態</li></ul>',
        '<ul><li><span class="s">CAG/LVG</span>・<span class="s">PCI</span>・<span class="s">Pressure/IVUS</span>・<span class="s">PCPS</span> を記録から入力</li><li><span class="s">画像</span>を取り込む</li><li><b>保存</b>（こまめに）</li></ul>',
        '<ul><li>医師の指示で不足項目を補う</li><li>秘書確認のチェック</li></ul>',
        '<ul><li><span class="s">カンファレンス</span>：シンチ・MDCT・UCG・負荷心電図・退院処方</li><li>J-PCI 項目を確認し登録フォームへ（手作業）</li></ul>',
        '<ul><li><span class="s">MACE</span>：受診日・イベント</li><li><span class="s">Restudy</span>：<b>前回 PCI 病変を取込</b>して評価を入力</li></ul>']),
    ('adm', '#6d4c41', '管理者', '診療科の管理者・医療情報<br>（役割：管理者）', 'r3', [
        '<ul><li>利用者と役割の登録（users.json）</li><li>医師・病院・Device の<span class="s">マスタ</span>、<span class="s">選択値マスタ</span>の整備</li></ul>',
        '', '',
        '<ul><li>確定済みの修正依頼に対応（医師が確定を解除）</li></ul>',
        '<ul><li><span class="s">集計</span>：件数・病変成功率・D2B 中央値・月別/疾病別</li></ul>',
        '<ul><li><span class="s">監査ログ</span>の点検・CSV 出力</li><li>バックアップの確認</li></ul>']),
    ('sys', '#546e7a', 'システム', '自動で行うこと', 'r4', [
        '<ul><li>ログインと役割の確認（5 回失敗で 15 分ロック）</li><li>新規作成時に主治医・紹介医をカテ記録へ写す</li></ul>',
        '<ul><li>手技時間・D2B などを自動計算</li><li>異常値をピンク表示</li></ul>',
        '<ul><li>JCS 区分・Type 提案・成功判定・HBR・CREDO・J-CTO</li><li>変更があると保存ボタンを赤で知らせる（移動の確認で「キャンセル」なら変更欄を黄色）</li><li>保存時に権限・同時更新を検査し記録</li></ul>',
        '<ul><li>確定後は全項目をロック</li><li>だれがいつ確定したか登録履歴と監査ログに残す</li></ul>',
        '<ul><li>危険因子・血行動態・LVG・予後をカテ記録/LVG から表示</li></ul>',
        '<ul><li>PCI 後の経過日数を計算</li><li>前回 PCI の病変・術後 %・間隔を写す</li></ul>']),
]
rows = ''
for k, col, name, sub, rc, cells in lanes:
    rows += f'<div class="lane" style="background:{col}">{name}<small>{sub}</small></div>'
    for i, c in enumerate(cells):
        key = ' key' if (k == 'dr' and i == 3) else ''
        rows += f'<div class="c {rc}{key}">{c}</div>' if c else '<div class="c e">―</div>'

body = f'''<div class="wrap">
<div class="sw">{ph_html}{rows}</div>
<div class="bottom">
  <div class="box"><h3>レポートの状態（だれが変えられるか）</h3>
    <div class="st"><span class="n" style="border-color:#1565c0;color:#1565c0">入力中</span>⇄<span class="n" style="border-color:#2e7d32;color:#2e7d32">確定</span>
      <span class="muted">確定・確定解除は医師・管理者。確定中は状態・照合・登録者以外を変更できない</span></div>
    <div class="st"><span class="n" style="border-color:#c62828;color:#c62828">未照合</span>⇄<span class="n" style="border-color:#2e7d32;color:#2e7d32">照合済</span>
      <span class="muted">照合は医師・管理者。<span class="s">一覧</span>で「未照合」だけを絞り込める</span></div>
    <p class="small muted" style="margin-top:1mm">確定・照合の切替は画面上の値の変更で、<b>保存して初めて記録</b>される。</p></div>
  <div class="box"><h3>現場で起きやすいことと、システムの動き</h3><ul>
    <li><b>保存せずに別の画面・患者へ</b> → 確認が出る（取消＝変更を捨てる／キャンセル＝留まって変更欄を黄色表示）</li>
    <li><b>2 台で同じレポートを編集</b> → 後から保存した側に「他の端末で更新されています」。再読込して入れ直す</li>
    <li><b>ログインの期限（480 分）切れ</b> → 入力内容は画面に残る。ログインし直して保存</li>
    <li><b>確定後に誤りを発見</b> → 医師が確定を解除して修正・再確定。変更の前後は記録に残る</li></ul></div>
  <div class="box"><h3>運用のポイント</h3><ul>
    <li>確定前の確認は<b>警告のみ</b>。施設として必須にする項目は運用で決める</li>
    <li>採血・ポリグラフ・電子カルテ・J-PCI は<b>未接続</b>のため転記。転記の確認役を決める</li>
    <li>本番は保存先をサーバーに固定し、端末に患者情報を残さない（config.js）</li>
    <li>役割と担当者の対応（例：看護師・技師に入力を任せるか）は施設で決める</li></ul></div>
</div></div>'''

html = page('ワークフロー図', '1 件のカテ検査について、検査前から経過観察まで、だれが・いつ・どの画面で何をするか（運用の例）', 'CL-WF', body,
            '職種と役割の対応・作業の分担は運用の例（システムが決めているのは役割ごとの権限と自動の処理）。画面名は青字。', CSS)
print(to_pdf('02_ワークフロー図_医療現場', html))
