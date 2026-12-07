from common import page, to_pdf

CSS = '''
.wrap { height: 100%; display: grid; grid-template-rows: auto auto 1fr; gap: 3.5mm; }
.journey { display: grid; grid-template-columns: repeat(7, 1fr); gap: 0; }
.jp { position: relative; margin-right: 5mm; background: #7a2e3a; color: #fff; border-radius: 2mm; padding: 2mm 2.5mm; text-align: center; }
.jp:last-child { margin-right: 0; }
.jp:not(:last-child)::after { content: "▶"; position: absolute; right: -4.6mm; top: 50%; transform: translateY(-50%); color: #7a2e3a; font-size: 11pt; }
.jp b { font-size: 11.5pt; display: block; } .jp span { font-size: 8pt; opacity: .92; }
.rec { display: grid; grid-template-columns: repeat(7, 1fr); gap: 0; }
.rc { margin-right: 5mm; border: 1.3px solid #d8b4ba; background: #fbf3f4; border-radius: 2mm; padding: 1.8mm 2.2mm; font-size: 8.3pt; line-height: 1.45; }
.rc:last-child { margin-right: 0; }
.rc .s { display: block; color: #1f5f9e; font-weight: 700; font-size: 8.8pt; margin-bottom: .5mm; }
.lowg { display: grid; grid-template-columns: 70mm 1fr 92mm; gap: 4mm; min-height: 0; }
.core { border: 2.5px solid #c9772e; border-radius: 4mm; background: #fffaf3; padding: 3.5mm 4.5mm; display: flex; flex-direction: column; gap: 3mm; justify-content: space-between; }
.core .h { text-align: center; font-size: 15pt; font-weight: 700; color: #8a4f15; }
.core .h small { display: block; font-size: 9pt; color: #6b4a2a; font-weight: 400; }
.secs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.8mm; }
.secs div { border: 1px solid #e0b98c; background: #fff; border-radius: 1.5mm; padding: 1.4mm 2mm; font-size: 8.3pt; line-height: 1.4; }
.secs b { color: #8a4f15; font-size: 9.2pt; }
.people .p { display: flex; gap: 2mm; align-items: flex-start; margin: 1.2mm 0; font-size: 8.6pt; line-height: 1.45; }
.people .p i { flex: none; margin-top: .4mm; }
.val { display: grid; grid-template-columns: 1fr 1fr; gap: 1.6mm; }
.val div { border: 1px solid #a9cfb2; background: #f6fbf7; border-radius: 1.5mm; padding: 1.2mm 2mm; font-size: 8.2pt; line-height: 1.4; }
.val b { color: #2e6b3a; display: block; font-size: 9pt; }
.lim div { border-color: #e0b0b0; background: #fff7f7; } .lim b { color: #b03030; }

.rc { font-size: 9.4pt !important; } .rc .s { font-size: 10pt !important; }
.jp b { font-size: 13pt !important; } .jp span { font-size: 9pt !important; }
.secs div { font-size: 9.6pt !important; padding: 2mm 2.5mm !important; } .secs b { font-size: 10.6pt !important; }
.people .p { font-size: 10pt !important; margin: 2.2mm 0 !important; }
.val div { font-size: 9.2pt !important; padding: 1.8mm 2.4mm !important; } .val b { font-size: 10pt !important; }
.core .box p { font-size: 9.6pt; line-height: 1.55; }
.hist { display: grid; grid-template-columns: auto 1fr auto 1fr auto 1fr auto; align-items: center; gap: 1.5mm; }
.ex { border: 1.6px solid #c9772e; background: #fff; border-radius: 2mm; padding: 1.5mm 2.5mm; font-size: 9.2pt; text-align: center; line-height: 1.35; }
.ex b { color: #8a4f15; font-size: 10pt; display: block; }
.pt { border: 1.6px solid #1565c0; background: #eef5fc; border-radius: 2mm; padding: 1.5mm 2.5mm; font-size: 9.2pt; text-align: center; }
.pt b { color: #1565c0; font-size: 10pt; display: block; }
.ln { font-size: 8.2pt; color: #00838f; text-align: center; line-height: 1.3; }
.ln::after { content: "⟶"; display: block; font-size: 15pt; line-height: 1; }
.lowg .box h3, .core h3 { font-size: 12pt; }
.secs { flex: 1; } .secs div { display: flex; flex-direction: column; justify-content: center; font-size: 10.6pt !important; } .secs b { font-size: 12pt !important; }
.people { display: flex; flex-direction: column; justify-content: space-around; } .people .p { font-size: 10.8pt !important; }
.val div { font-size: 9.8pt !important; } .val b { font-size: 10.6pt !important; }
.box.people h3 { font-size: 12.5pt; }
'''

steps = [('受診・紹介', '外来・紹介元'), ('入院・検査前', '適応の判断・準備'), ('冠動脈造影', 'CAG・LVG'), ('治療・評価', 'PCI・FFR/IVUS・PCPS'),
         ('病棟・退院', '結果の説明・処方'), ('検討・報告', 'カンファレンス・報告書'), ('経過観察', '外来・再検')]
recs = [
    ('患者情報入力', '基本情報・紹介元・感染症・アレルギー・病歴総括'),
    ('カテ記録', '緊急度・目的・診断・採血・身長体重・危険因子と既往（前回からコピー可）'),
    ('CAG/LVG', 'セグメント狭窄・側副血行・グラフト・病変枝数・SYNTAX・左室造影'),
    ('PCI・Pressure/IVUS・画像・PCPS', '病変ごとの治療と Device・TIMI・成否・合併症・FFR・IVUS・代表画像・補助循環'),
    ('カテ記録・カンファレンス', '合併症・転帰・退院時の検査値・退院処方'),
    ('検査報告書・確定・照合', '医師が確定し照合。A4 の報告書を主治医・紹介医へ'),
    ('MACE・Restudy・集計', 'イベント（最大 5 回）・再狭窄/TLR・診療実績'),
]

body = f'''<div class="wrap">
<div class="journey">{''.join(f'<div class="jp"><b>{a}</b><span>{b}</span></div>' for a, b in steps)}</div>
<div class="rec">{''.join(f'<div class="rc"><span class="s">{a}</span>{b}</div>' for a, b in recs)}</div>
<div class="lowg">
  <div class="box people"><h3>関わる人と役割</h3>
    <div class="p"><i class="tag dr">医師</i><span><b>術者・主治医</b>：所見と治療の判断、確定・照合、報告書</span></div>
    <div class="p"><i class="tag sec">秘書</i><span><b>医療秘書・クラーク等</b>：記録用紙・装置の値・他検査の転記、画像の取込</span></div>
    <div class="p"><i class="tag adm">管理者</i><span><b>診療科の管理者・医療情報</b>：利用者・マスタ・選択値、監査ログ、集計</span></div>
    <div class="p"><i class="tag vw">閲覧</i><span><b>参照する職員</b>：見るだけ</span></div>
    <div class="p"><i class="tag none">外部</i><span><b>紹介医・病棟</b>：検査報告書を受け取る（システムは使わない）</span></div>
    <p class="small muted" style="margin-top:1.5mm">看護師・臨床工学技士・放射線技師に入力を任せるかは施設で決め、適した役割を割り当てる。</p></div>

  <div class="core"><div class="h">1 回のカテ検査 ＝ 1 冊のレポート<small>患者ごとに検査を重ねていき、前回の情報を次に生かす</small></div>
    <div class="secs">
      <div><b>カテ記録</b><br>適応・手技・採血・血行動態・危険因子・合併症・転帰</div>
      <div><b>CAG/LVG</b><br>冠動脈の所見と左室機能</div>
      <div><b>PCI</b><br>病変 ×（最大 5）・Device（各 10）・J-PCI 項目・出血/血栓リスク・AMI 時刻</div>
      <div><b>Pressure/IVUS</b><br>生理学的評価・血管内画像</div>
      <div><b>画像</b><br>シネ・心電図・IVUS・X-P の代表画像</div>
      <div><b>PCPS</b><br>補助循環の時刻・設定・転帰</div>
      <div><b>カンファレンス</b><br>他検査・方針・退院処方</div>
      <div><b>MACE</b><br>経過中のイベント</div>
      <div><b>Restudy</b><br>前回 PCI 病変の再評価</div>
    </div>
    <div class="box" style="border-color:#9db8d6;background:#f9fbfe"><h3 style="color:#1565c0">同じ患者の検査を重ねる（カテ履歴で行き来できる）</h3>
      <div class="hist">
        <div class="pt"><b>患者</b>1 人</div><div class="ln">新規作成</div>
        <div class="ex"><b>1 回目</b>CAG（診断）</div><div class="ln">前回からコピー<br>過去の CAG 所見</div>
        <div class="ex"><b>2 回目</b>PCI（治療）</div><div class="ln">前回 PCI 病変を取込</div>
        <div class="ex"><b>3 回目</b>Restudy（再検）</div></div>
      <p class="small muted" style="margin-top:1.5mm">採血・危険因子・身長体重は前回から、CAG 所見・コメントは選んだ過去の検査から写せる。写した後は別の記録（元を直しても変わらない）。</p></div>
    <div class="box" style="border-color:#e0b98c"><p><b>病変でつなぐ</b>：CAG で見つけた狭窄（例 #6）を PCI の標的にし、FFR/IVUS・画像・次回の Restudy で同じ病変として追う。<b>状態</b>：入力中 → 医師が確定（以後ロック）→ 照合。</p></div>
  </div>

  <div style="display:flex;flex-direction:column;gap:3mm;justify-content:space-between">
    <div class="box"><h3>現場にとっての価値</h3><div class="val">
      <div><b>二度入力しない</b>危険因子・透視時間・Hb/Cr などを J-PCI・カンファで共有</div>
      <div><b>記録の質</b>自動判定・確定前の確認で抜けと食い違いに気づく</div>
      <div><b>判断の材料</b>HBR・CREDO・J-CTO・SYNTAX・D2B を画面で確認</div>
      <div><b>記録を守る</b>確定ロック・同時編集の検知・監査ログ</div>
      <div><b>伝える</b>A4 の検査報告書をすぐ印刷</div>
      <div><b>振り返る</b>件数・病変成功率・D2B 中央値・月別/疾病別</div></div></div>
    <div class="box"><h3>現時点の限界（運用で補う）</h3><div class="val lim">
      <div><b>外部連携なし</b>電子カルテ・採血・ポリグラフ・J-PCI 送信・DICOM は手入力・手作業</div>
      <div><b>病変に共通 ID なし</b>病変名を変えると QCA 取得・画像との対応が切れる</div>
      <div><b>病変数の欄が 3 つ</b>PCI 基本・J-PCI・CAG の病変数は連動しない</div>
      <div><b>報告書の表示</b>選択値はコードのまま印刷（表示名・言語に置き換えない）</div></div></div>
  </div>
</div></div>'''

html = page('システム全体の概念図', '患者の経過に沿って、どの場面で何を記録し、だれが使い、何の役に立つか', 'CL-CP', body,
            '経過と記録の対応・職種の分担は運用の例。限界は 12/01 の各説明書でソースから確認した事項。', CSS)
print(to_pdf('04_システム全体の概念図_医療現場', html))
