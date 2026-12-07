from common import page, to_pdf

CSS = '''
.g { display: grid; grid-template-columns: 92mm 9mm 1fr 9mm 92mm; height: 100%; }
.col { display: flex; flex-direction: column; gap: 2.2mm; }
.col > .box { flex: 1; display: flex; flex-direction: column; justify-content: center; }
.mid > .box, .mid > .rep { flex: none; }
.mid .box p, .mid .box li { font-size: 8.8pt !important; }
.mid table.t td, .mid table.t th { font-size: 8.6pt; }
.col .box p { font-size: 8.8pt; }
.col .box h4 { font-size: 10.2pt; }
.colh { font-size: 11pt; font-weight: 700; color: #fff; background: #7a2e3a; border-radius: 1.5mm; padding: 1mm 3mm; }
.src { border-left: 4px solid #b45f06; }
.src h4 { display: flex; justify-content: space-between; align-items: baseline; }
.src h4 span { font-size: 7.8pt; color: #6b7f88; font-weight: 400; }
.mid { border: 2.5px solid #1f3b57; border-radius: 3.5mm; background: #f7fafc; padding: 3mm 4mm; display: flex; flex-direction: column; gap: 3mm; justify-content: space-between; }
.mid .t { font-size: 12.5pt; font-weight: 700; color: #1f3b57; text-align: center; }
.mid .t small { display: block; font-size: 8.5pt; color: #4a5d66; font-weight: 400; }
.scr { display: grid; grid-template-columns: 1fr 1fr; gap: 1.6mm; }
.scr div { border: 1px solid #9db8d6; background: #eef5fc; border-radius: 1.5mm; padding: 1.6mm 2.5mm; font-size: 8.8pt; line-height: 1.4; }
.scr b { font-size: 10pt; color: #1f3b57; }
.rep { border: 2px solid #c9772e; background: #fffaf3; border-radius: 2.5mm; padding: 2mm 3mm; text-align: center; }
.rep b { font-size: 11pt; color: #8a4f15; }
.rep p { font-size: 8.2pt; margin: .5mm 0 0; }
.use { border-left: 4px solid #2e7d32; }
.use h4 .who { font-size: 7.8pt; color: #2e6b3a; font-weight: 400; margin-left: 1.5mm; }
.arrow { flex-direction: column; font-size: 8pt; gap: 1mm; text-align: center; line-height: 1.2; }
.arrow b { font-size: 22pt; color: #8a9aa1; }
'''

src = [
    ('外来・病棟・医事', '患者基本情報', '患者 ID・氏名・生年月日・保険・アレルギー・感染症・病歴総括', 'man'),
    ('病棟・検査部', '採血・身体所見', '入院時/退院時の検査値・CBC・血ガス・身長体重', 'man'),
    ('病歴・問診', '危険因子・既往', 'DM・HT・HL・喫煙・心筋梗塞/心不全・PCI/CABG 歴・腎不全', 'man'),
    ('カテ室（看護・技師・術者）', '手技の記録', '術者・助手・アプローチ・シース・造影剤量・透視時間・総線量・開始/終了時刻', 'man'),
    ('ポリグラフ', '血行動態', 'RA〜Ao の圧（収縮/拡張/平均）・CO・CI', 'man'),
    ('造影・解析装置', '冠動脈造影・左室造影', 'セグメント狭窄・側副血行・グラフト・QCA・LVG 容積/EF・壁運動', 'man'),
    ('圧ワイヤー・IVUS', '生理学的評価', 'FFR 等・IVUS の血管/内腔面積・プラーク性状', 'man'),
    ('シネ・心電図・IVUS・X-P', '画像', '代表画像を取り込み、方向・対象病変・所見を付ける', 'img'),
    ('救急・AMI', '時刻', '発症・入電・現着・来院・カテ室入室・初回 Device', 'man'),
    ('外来フォロー・再検', '経過', 'MACE（死亡・ACS・脳卒中・心不全・出血・再血行再建）・再検査', 'man'),
]
src_html = ''.join(f'''<div class="box src"><h4>{t}<span>{w}</span></h4><p><i class="tag {k}">{'手入力' if k=='man' else '取込'}</i> {d}</p></div>''' for w, t, d, k in src)

use = [
    ('検査報告書（A4）', '主治医・紹介医・カルテ', '適応・手技の概要・所見・治療（PCI）・合併症・結論と方針を 1 枚に。印刷／PDF'),
    ('カンファレンス', 'ハートチーム・病棟', '危険因子・血行動態・LVG・予後をカテ記録から参照。シンチ・MDCT・UCG・負荷心電図・退院処方を記録'),
    ('J-PCI レジストリ', '登録担当', 'J-PCI の項目を画面にそろえて入力。登録フォームへの送信は未接続（画面を見て登録）'),
    ('診療実績・質の指標', '診療科・管理者', '検査件数・PCI 件数・緊急・確定/照合済・病変成功率・D2B 中央値・月別/疾病別/検査項目別'),
    ('経過観察', '外来・研究', 'MACE の記録（最大 5 回）、Restudy で前回 PCI 病変の再狭窄・TLR を評価'),
    ('記録の説明責任', '医療情報・医療安全', '監査ログ：だれが・いつ・どの患者/レポートを見て、何を変えたか。CSV で出力'),
]
use_html = ''.join(f'''<div class="box use"><h4>{t}<span class="who">→ {w}</span></h4><p>{d}</p></div>''' for t, w, d in use)

body = f'''<div class="g">
<div class="col"><div class="colh">① 情報が生まれる場所（現場）</div>{src_html}</div>
<div class="arrow"><b>▶</b>入力<br>取込</div>
<div class="mid">
  <div class="t">心カテーテルレポート<small>院内の PC のブラウザから入力。1 回の検査を 1 つのレポートにまとめる</small></div>
  <div class="scr">
    <div><b>患者情報入力</b><br>患者基本情報・病歴総括</div>
    <div><b>カテ記録</b><br>適応・手技・採血・危険因子・血行動態・合併症・転帰</div>
    <div><b>CAG/LVG</b><br>冠動脈所見・側副血行・グラフト・左室造影</div>
    <div><b>PCI</b><br>病変・Device・結果・J-PCI・出血/血栓リスク・AMI 時刻</div>
    <div><b>Pressure/IVUS・画像</b><br>FFR・IVUS・代表画像</div>
    <div><b>PCPS</b><br>補助循環の時刻・設定・転帰</div>
    <div><b>カンファレンス</b><br>他検査・方針・退院処方</div>
    <div><b>MACE・Restudy</b><br>イベント・再検の評価</div>
  </div>
  <div class="box" style="border-color:#2e7d32;background:#f3faf4"><h4><i class="tag auto">自動</i> 入力すると自動で計算・判定（保存はしない値もある）</h4>
    <ul class="small"><li>年齢・BSA・BMI・手技時間・D2B など AMI の各時間・PCI 後の経過日数</li>
      <li>LVG 指標（EDV/ESV と BSA・HR から）・IVUS の面積率/偏心率</li>
      <li>狭窄度の JCS 区分・ACC/AHA Type の提案・病変成功の判定（術後 ≤25% かつ TIMI 3）</li>
      <li>HBR 判定・CREDO-Kyoto スコア・J-CTO スコア、異常値のピンク表示</li></ul></div>
  <div class="box" style="border-color:#c62828;background:#fff5f5"><h4><i class="tag warn">確認</i> 確定前の確認（警告のみ・確定は止めない）</h4>
    <p class="small">未入力：施行日・性別・生年月日・身長体重・待機/緊急・目的・術者・アプローチ・手技時刻・造影剤量・透視時間・総線量・危険因子と既往・合併症の有無／CAG：Dominance・狭窄度・病変枝数／PCI：病変ごとの Type・de novo・術前後の狭窄度・TIMI・成否・CTO の閉塞期間と J-CTO・手技関連合併症。食い違い：成否と自動判定、Type と自動提案</p></div>
  <div class="box"><h4>だれが入力し、だれが確定するか（役割は施設で割り当てる）</h4>
    <table class="t"><tr><th>役割</th><th>できること</th><th>現場での割り当ての例</th></tr>
      <tr><td><i class="tag sec">秘書</i></td><td>入力・保存（確定・照合はできない）</td><td>医療秘書・クラークなど入力を担当する人</td></tr>
      <tr><td><i class="tag dr">医師</i></td><td>入力・保存・確定・照合・レポート削除</td><td>術者・主治医</td></tr>
      <tr><td><i class="tag adm">管理者</i></td><td>全操作・マスタ・選択値・監査ログ・患者削除</td><td>診療科の管理者・医療情報担当</td></tr>
      <tr><td><i class="tag vw">閲覧</i></td><td>見るだけ</td><td>参照のみの職員</td></tr></table></div>
  <div class="rep"><b>保存 → 医師が確定・照合</b><p>確定後は内容を変更できない（直すときは医師が確定を解除）。保存・変更はすべて記録に残る</p></div>
</div>
<div class="arrow"><b>▶</b>活用</div>
<div class="col"><div class="colh" style="background:#2e6b3a">② 情報が使われる場面</div>{use_html}
  <div class="box" style="border-style:dashed;border-color:#90a4ae"><h4 style="color:#607d8b">未接続（現在は手入力・転記）</h4>
    <p class="small">電子カルテ（取得）・検査システム（採血取得）・ポリグラフ（数値取得）・J-PCI 登録フォーム：画面にボタンはあるが「連携は未設定」と表示。DICOM 画像サーバーとも接続しない</p></div></div>
</div>'''

html = page('データフロー図', '診療の現場で生まれた情報が、どの画面に入り、どのような形で現場に戻るか', 'CL-DF', body,
            '手入力＝担当者が画面に入力（外部の装置・システムからの自動取得は無い）。取込＝ファイルを画面に追加（1 枚 1.5MB まで）。自動計算・判定・確定前の確認は frontend/src/utils/clinical.ts・calc.ts。', CSS)
print(to_pdf('01_データフロー図_医療現場', html))
