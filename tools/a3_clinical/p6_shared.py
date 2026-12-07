from common import page, to_pdf

CSS = '''
.g { height: 100%; display: grid; grid-template-columns: 1fr 96mm; gap: 4mm; }
.left { display: flex; flex-direction: column; gap: 2.5mm; min-height: 0; }
.lead { border: 2px solid #7a2e3a; border-radius: 2.5mm; background: #fbf3f4; padding: 2.2mm 3.5mm; font-size: 10.2pt; line-height: 1.5; }
.lead b { color: #7a2e3a; }
table.m { border-collapse: separate; border-spacing: 0 1.3mm; width: 100%; flex: 1; }
table.m th { font-size: 9pt; text-align: left; color: #5a2a33; padding: 0 2mm; }
table.m td { background: #fff; border-top: 1px solid #d5dde0; border-bottom: 1px solid #d5dde0; padding: 1.2mm 2mm; font-size: 9.2pt; line-height: 1.4; vertical-align: middle; }
table.m td:first-child { border-left: 4px solid #7a2e3a; border-radius: 1.5mm 0 0 1.5mm; font-weight: 700; color: #1f3b57; width: 50mm; }
table.m td:last-child { border-right: 1px solid #d5dde0; border-radius: 0 1.5mm 1.5mm 0; width: 18mm; text-align: center; }
table.m td.src { width: 34mm; color: #1565c0; font-weight: 700; }
table.m td.arr { width: 6mm; color: #8a9aa1; font-size: 13pt; padding: 0; text-align: center; background: transparent; border: 0; }
.chip { display: inline-block; border: 1px solid #b6c6cd; background: #f6f9fa; border-radius: 3mm; padding: .1mm 2mm; margin: .4mm .6mm .4mm 0; font-size: 8.6pt; white-space: nowrap; }
.chip.rp { border-color: #c9772e; background: #fff6ec; } .chip.jp { border-color: #2f6db0; background: #eef5fc; } .chip.cf { border-color: #00897b; background: #eefaf8; } .chip.ck { border-color: #c62828; background: #fff5f5; }
.k { display: inline-block; font-size: 7.6pt; font-weight: 700; color: #fff; border-radius: .8mm; padding: .2mm 1.4mm; }
.k1 { background: #2f6db0; } .k2 { background: #2e7d32; } .k3 { background: #00838f; }
.right { display: flex; flex-direction: column; gap: 3mm; }
.right .box { flex: 1; display: flex; flex-direction: column; justify-content: center; }
.right .box p, .right .box li { font-size: 10.2pt; line-height: 1.6; }
.right .box h3 { font-size: 12.5pt; }
'''

rows = [
    ('患者 ID・氏名・性別・生年月日', '患者情報入力・カテ記録', ['全画面のヘッダ', ('rp', '検査報告書'), '一覧', ('ck', '確定前の確認')], 'k1', '共有'),
    ('感染症（HBs・HCV・HIV ほか）・既往歴', '患者情報入力', [('cf', 'カンファレンス')], 'k1', '共有'),
    ('施行日・Cine No・PCI No', 'カテ記録', ['全画面のヘッダ', '一覧・集計', ('rp', '検査報告書')], 'k1', '共有'),
    ('施行日', 'カテ記録', ['画像の撮影日（追加時の初期値）', 'MACE の PCI 日（施行日を反映）'], 'k3', '複写'),
    ('危険因子・既往・併存症', 'カテ記録', [('jp', 'J-PCI'), ('cf', 'カンファレンス'), ('ck', '確定前の確認')], 'k1', '共有'),
    ('透視時間・造影剤（種類・量）', 'カテ記録', [('jp', 'J-PCI（手技情報）'), ('rp', '検査報告書'), ('ck', '確定前の確認')], 'k1', '共有'),
    ('Hb・Cr', 'カテ記録', [('jp', 'J-PCI（術前）')], 'k1', '共有'),
    ('HBs 抗原・HCV 抗体', 'カテ記録', [('cf', 'カンファレンス（感染症）')], 'k1', '共有'),
    ('身長・体重', 'カテ記録', ['BSA・BMI', 'LVG 指標の計算', ('cf', 'カンファレンス')], 'k2', '計算'),
    ('血行動態（圧・CO・CI・HR）', 'カテ記録', [('cf', 'カンファレンス'), 'LVG 指標の計算（HR）'], 'k1', '共有'),
    ('予後（死亡日・確認日）', 'カテ記録', [('cf', 'カンファレンス')], 'k1', '共有'),
    ('SYNTAX・Euro・Japan スコア', 'CAG/LVG', ['PCI（基本）'], 'k1', '共有'),
    ('LVG 値（EDV・ESV・EF ほか）', 'CAG/LVG', [('cf', 'カンファレンス')], 'k1', '共有'),
    ('PCI の病変（標的・術前後・TIMI・成否）', 'PCI', ['PCI の全タブ', ('jp', 'J-PCI'), ('rp', '検査報告書'), '集計（病変成功率）', '画像の対象病変（候補）'], 'k1', '共有'),
    ('QCA（Ref・%DS・MLD）', 'Pressure/IVUS', ['PCI の病変の術前/術後（QCA 取得）'], 'k3', '複写'),
    ('AMI の時刻', 'PCI（AMI）', ['D2B などの計算', '集計（D2B 中央値）'], 'k2', '計算'),
    ('CAG コメント', 'CAG/LVG', [('cf', 'カンファレンス（コピー）')], 'k3', '複写'),
    ('前回の採血・危険因子・身長体重', '前回のレポート', ['今回のカテ記録（前回からコピー）'], 'k3', '複写'),
    ('過去の CAG 所見・コメント', '選んだ過去のレポート', ['今回の CAG/LVG・カテ記録'], 'k3', '複写'),
    ('前回 PCI の病変・術後 %', '前回の PCI レポート', ['Restudy（前回 PCI 病変を取込）'], 'k3', '複写'),
]


def chips(xs):
    out = ''
    for x in xs:
        cls, t = x if isinstance(x, tuple) else ('', x)
        out += f'<span class="chip {cls}">{t}</span>'
    return out


trs = ''.join(f'<tr><td>{a}</td><td class="src">{b}</td><td class="arr">→</td><td>{chips(c)}</td><td><span class="k {k}">{kt}</span></td></tr>' for a, b, c, k, kt in rows)

body = f'''<div class="g">
<div class="left">
  <div class="lead"><b>一度入れた情報を、必要な場面で使い回す。</b>同じ情報を画面ごとに入れ直さないため、転記の手間と食い違いが減る。
    <span class="k k1">共有</span> 入れる画面は 1 つ（他の画面は表示のみ。直せばすべてに反映）
    <span class="k k2">計算</span> 入力から自動で計算
    <span class="k k3">複写</span> その時の値を写す（以後は別の記録）</div>
  <table class="m"><tr><th>情報</th><th>入れる画面</th><th></th><th>使われる場所</th><th>種類</th></tr>{trs}</table>
  <div class="legend"><span class="chip rp">検査報告書</span><span class="chip jp">J-PCI</span><span class="chip cf">カンファレンス</span><span class="chip ck">確定前の確認</span><span class="muted">使われる場所の色分け。表示のみの欄は薄い青・点線の枠で、「〇〇で編集 →」から入れる画面へ移れる。</span></div>
</div>

<div class="right">
  <div class="box"><h3>人と人の間で共有されること</h3><ul>
    <li><b>状態</b>：入力中／確定、未照合／照合済が一覧とサイドメニューで全員に見える。一覧で「未照合」だけを探せる</li>
    <li><b>登録履歴</b>：だれが・いつ保存／確定したか（追加のみ）</li>
    <li><b>変更履歴</b>：このレポートで、だれが・いつ・どの項目を・何から何に変えたか。確定解除後の変更には印</li>
    <li><b>秘書確認</b>・提出・QCA の済みのチェック</li></ul></div>
  <div class="box"><h3>同じレポートを複数の人が触るとき</h3><ul>
    <li>保存は 1 件まるごと。<b>後から保存した人</b>に「他の端末で更新されています」と出て保存されない → 再読込して入れ直す</li>
    <li>入力の担当範囲（例：カテ室の記録は A、所見は医師）を決めておくと重なりが減る</li>
    <li>確定後はだれも変更できない（医師が解除するまで）</li></ul></div>
  <div class="box"><h3>施設全体で共有するもの</h3><ul>
    <li><b>マスタ</b>：医師・紹介病院・Device の候補</li>
    <li><b>選択値マスタ</b>：選択肢と表示名（施設で 26 分類を変更可）</li>
    <li><b>集計</b>：一覧の絞込に合わせた件数・成功率・D2B</li>
    <li><b>監査ログ</b>：管理者が点検（閲覧・変更の記録）</li></ul></div>
  <div class="box" style="border-color:#e0a0a0;background:#fff8f8"><h3 style="color:#b03030">注意すること</h3><ul>
    <li><b>複写</b>は写した時点の値。元を直しても写した先は変わらない</li>
    <li>病変名を変えると <b>QCA 取得</b>・画像との対応が切れる</li>
    <li>病変数の欄は PCI 基本・J-PCI・CAG で別々（連動しない）</li>
    <li>患者とレポートは別々に保存。レポートの保存に失敗しても患者の変更は残る</li>
    <li>検査報告書は選択肢を<b>コードのまま</b>印刷（表示名に置き換えない）</li></ul></div>
</div>
</div>'''

html = page('共有データの概念図', '入力した臨床情報が、どの画面・帳票・登録で使われ、職員の間で何が共有されるか', 'CL-SD', body,
            '共有＝model/ownership.ts の主画面の定義。複写＝各画面のボタン。注意点は 12/01 の各説明書でソースから確認した事項。', CSS)
print(to_pdf('06_共有データの概念図_医療現場', html))
