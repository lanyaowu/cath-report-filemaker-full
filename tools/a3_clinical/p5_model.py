from common import page, to_pdf

CSS = '''
.g { height: 100%; display: grid; grid-template-columns: 70mm 1fr 84mm; gap: 4mm; }
.pt { border: 2px solid #1565c0; border-radius: 3mm; background: #f4f8fd; padding: 3mm; display: flex; flex-direction: column; gap: 2mm; }
.pt .h, .ex .h { font-size: 13.5pt; font-weight: 700; }
.pt .h { color: #1565c0; } .h small { font-size: 8.4pt; font-weight: 400; color: #4a5d66; display: block; }
.it { border: 1px solid #b9cfe6; background: #fff; border-radius: 1.6mm; padding: 1.5mm 2.2mm; font-size: 8.8pt; line-height: 1.45; flex: 1; display: flex; flex-direction: column; justify-content: center; }
.it b { color: #1f3b57; font-size: 9.6pt; }
.it code, .c code { font-family: inherit; font-size: 7.4pt; color: #7a8a91; }
.mid { display: flex; flex-direction: column; gap: 3mm; min-height: 0; }
.rel { display: flex; align-items: center; gap: 2mm; font-size: 9pt; color: #33515c; }
.rel b { font-size: 16pt; }
.ex { flex: 1; border: 2.5px solid #c9772e; border-radius: 3.5mm; background: #fffaf3; padding: 3mm; display: grid; grid-template-columns: repeat(3, 1fr); grid-template-rows: auto repeat(4, 1fr); gap: 2mm; min-height: 0; }
.ex .h { grid-column: 1 / -1; color: #8a4f15; display: flex; justify-content: space-between; align-items: baseline; }
.ex .h small { display: inline; }
.c { border: 1.2px solid #e0b98c; background: #fff; border-radius: 2mm; padding: 1.6mm 2.3mm; font-size: 8.6pt; line-height: 1.45; }
.c h4 { margin: 0 0 .6mm; font-size: 10pt; color: #8a4f15; display: flex; justify-content: space-between; align-items: baseline; }
.c h4 span { font-size: 7.6pt; color: #1f5f9e; font-weight: 400; }
.c ul { margin: 0; padding-left: 3.8mm; } .c li { margin: .1mm 0; }
.c.les { border: 2px solid #b0392b; background: #fff7f7; }
.c.les h4 { color: #b0392b; }
.right { display: flex; flex-direction: column; gap: 3mm; }
.right .box { flex: none; }

.c { font-size: 10.2pt !important; line-height: 1.55 !important; } .c h4 { font-size: 11.4pt !important; } .c h4 span { font-size: 8.4pt !important; }
.c li { margin: .5mm 0 !important; }
.it { font-size: 10pt !important; } .it b { font-size: 11pt !important; display: block; margin-bottom: .5mm; }
.right .box { flex: 1 !important; } .right .box p, .right .box li { font-size: 9.4pt; line-height: 1.55; } .right .box h3 { font-size: 12pt; }
.right table.t td, .right table.t th { font-size: 9pt; }
.rel { font-size: 10pt !important; }
'''

body = '''<div class="g">
<div class="pt"><div class="h">患者<small>1 人に 1 件。検査を重ねても同じ記録を使う</small></div>
  <div class="it"><b>識別</b>病院の患者 ID（重複不可）・氏名・フリガナ・性別・生年月日<code>patientId・name・kana・sex・birthDate</code></div>
  <div class="it"><b>連絡・保険</b>住所・電話・緊急連絡先・保険</div>
  <div class="it"><b>安全に関わる情報</b>アレルギー（造影剤・薬剤・ラテックス・ヨード）、感染症（HBs・HCV・HIV・梅毒・MRSA）、DNAR<code>allergy・infection・dnar</code></div>
  <div class="it"><b>担当</b>主治医・病棟・紹介元（病院・医師）</div>
  <div class="it"><b>病歴</b>既往歴・家族歴・内服メモ、病歴総括（入退院・診断・要約）<code>pastHistory・admissions[ ]</code></div>
  <div class="it" style="border-color:#9db8d6;background:#eef5fc"><b>検査の一覧</b>この患者のカテ検査を施行日順に表示（カテ履歴）。前回の値をコピーする元になる</div>
</div>

<div class="mid">
  <div class="rel"><b>⟶</b>1 人の患者に、カテ検査が何回でも（1 回 ＝ 1 件のレポート）。<span class="muted">レポートは患者 ID ではなく内部の番号（patientRef）で患者を指す</span></div>
  <div class="ex"><div class="h">1 回のカテ検査（レポート）<small>施行日・Cine No・PCI No・状態（入力中/確定）・照合・登録履歴</small></div>
    <div class="c"><h4>適応・背景<span>カテ記録</span></h4><ul><li>待機/緊急・目的（CAG・PCI・S-G・EVT・Follow-up）・診断・治療方針</li><li>危険因子・既往・併存症</li><li>担癌・大動脈疾患</li></ul></div>
    <div class="c"><h4>検査値・身体<span>カテ記録</span></h4><ul><li>入院時・CBC・内分泌・退院時・血ガス</li><li>HBs 抗原・HCV 抗体</li><li>身長・体重・体温（BSA・BMI は計算）</li></ul></div>
    <div class="c"><h4>手技<span>カテ記録</span></h4><ul><li>術者・助手・主治医・紹介医</li><li>アプローチ・シース・造影剤（種類・量）</li><li>透視時間・総線量・開始/終了時刻</li><li>血行動態（RA〜Ao・CO・CI）・合併症・転帰</li></ul></div>
    <div class="c"><h4>冠動脈造影<span>CAG</span></h4><ul><li>Dominance・セグメントごとの狭窄度（JCS 区分）</li><li>側副血行（最大 5）・バイパスグラフト（最大 4）</li><li>病変枝数（LMT・LAD・LCX・RCA）・SYNTAX・Euro・Japan</li></ul></div>
    <div class="c les"><h4>病変（標的）<span>PCI・最大 5</span></h4><ul><li>標的セグメント（例 #6）・Type（ACC/AHA）・de novo/再狭窄</li><li>術前/術後の狭窄度・TIMI・成否・CTO（閉塞期間・J-CTO）・分岐部</li><li><b>Device</b>（最大 10）：種類・名称・径・長さ・拡張圧</li></ul></div>
    <div class="c"><h4>左室造影<span>LVG</span></h4><ul><li>EDV・ESV・EF・CO・CI・LVEDP</li><li>壁運動（AHA 1〜7）・MR・血栓・瘤</li><li>大動脈造影（AR）</li></ul></div>
    <div class="c"><h4>PCI 全体<span>PCI</span></h4><ul><li>結果・合併症・Killip・ガイディング（5）・マイクロ（4）・GW（5）</li><li>J-PCI 項目（背景・術前・術後・手技情報）</li><li>出血/血栓リスク：HBR・CREDO-Kyoto・DAPT 期間</li><li>AMI の時刻（発症〜初回 Device、D2B）</li></ul></div>
    <div class="c"><h4>生理学的評価・画像<span>Pressure/IVUS・画像</span></h4><ul><li>圧ワイヤー（病変ごと・最大 5）：FFR 等・QCA</li><li>IVUS（同じ病変と対）：面積・プラーク性状</li><li>画像：種類・方向・対象病変・所見・代表画像</li></ul></div>
    <div class="c"><h4>補助循環<span>PCPS</span></h4><ul><li>心停止〜開始の時刻・初回心電図・ROSC</li><li>送脱血部位・サイズ・流量・離脱・転帰</li></ul></div>
    <div class="c"><h4>検討・退院<span>カンファレンス</span></h4><ul><li>NYHA・CCS・経過・当院 PCI 歴</li><li>シンチ・MDCT・UCG・負荷心電図（未実施も記録）</li><li>退院処方</li></ul></div>
    <div class="c"><h4>経過<span>MACE</span></h4><ul><li>最大 5 回：死亡・ACS・脳卒中・心不全・出血・再血行再建・その他</li><li>当院最終受診日</li></ul></div>
    <div class="c"><h4>再検<span>Restudy</span></h4><ul><li>再検日・間隔</li><li>前回 PCI 病変ごとの前回%・今回%・Late loss・再狭窄・TLR</li></ul></div>
  </div>
</div>

<div class="right">
  <div class="box" style="border-color:#b0392b"><h3 style="color:#b0392b">病変を軸に見る</h3>
    <p>同じ狭窄を、画面をまたいで同じ病変として扱う（共通の番号は持たず、名前と順番で対応させる）。</p>
    <ul><li><b>CAG</b> のセグメント（#1〜#15 等）→ PCI の標的の候補</li>
      <li><b>PCI</b> の病変 i は PCI の全タブで同じ</li>
      <li><b>圧ワイヤー</b>の病変 N と <b>IVUS</b> の N は対</li>
      <li>病変名が一致すると <b>QCA 取得</b>で PCI に術前/術後値</li>
      <li><b>画像</b>の対象病変、<b>Restudy</b> は前回 PCI から</li></ul>
    <p class="small muted" style="margin-top:1mm">病変名を後から変えると対応が切れるため、名付け方を決めておく。</p></div>
  <div class="box"><h3>入力するもの／計算されるもの</h3>
    <table class="t"><tr><th>計算（保存しない）</th><th>元の入力</th></tr>
      <tr><td>年齢</td><td>生年月日・施行日</td></tr>
      <tr><td>BSA・BMI</td><td>身長・体重</td></tr>
      <tr><td>手技時間</td><td>開始・終了時刻</td></tr>
      <tr><td>D2B・各区間の時間</td><td>AMI の時刻</td></tr>
      <tr><td>PCI 後の経過日数</td><td>PCI を行った日・受診日</td></tr></table>
    <p class="small muted" style="margin-top:1mm">LVG 指標・JCS 区分・HBR・CREDO・J-CTO・Type 提案・成功判定は画面で計算・提示し、医師が確認して入力欄に反映するものもある。</p></div>
  <div class="box"><h3>マスタと選択肢</h3><ul>
    <li><b>マスタ</b>：医師・紹介病院・Device の一覧（入力の候補）</li>
    <li><b>選択値マスタ</b>：40 分類の選択肢。施設で変えられる 26、標準の分類 14（TIMI・ACC/AHA Type・NYHA・CCS・J-PCI 等）</li>
    <li>レポートには選択肢の<b>コード</b>を保存。表示名・言語は後から変えても過去の記録はそのまま</li></ul></div>
  <div class="box"><h3>記録の管理情報</h3><ul>
    <li>状態（入力中/確定）・照合・秘書確認・提出・QCA の済み</li>
    <li>登録履歴（だれが・いつ保存/確定したか。追加のみ）</li>
    <li>監査ログ（閲覧・変更の前後。別に保管）</li></ul></div>
</div>
</div>'''

html = page('データモデルの構成図', '患者と 1 回ごとのカテ検査に、どのような臨床情報をどのまとまりで記録しているか', 'CL-DM', body,
            '主な項目のみ（全 1,148 項目）。括弧内の英字は画面の名前またはデータ上の名前。型の定義は frontend/src/types/model.ts。', CSS)
print(to_pdf('05_データモデル構成図_医療現場', html))
