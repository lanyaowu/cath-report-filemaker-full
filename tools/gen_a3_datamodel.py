#!/usr/bin/env python3
"""データモデル構成図（A3 横・1p）。Graphviz の SVG を HTML に載せ、Chrome で PDF にする。"""
import pathlib, subprocess, html

OUT = pathlib.Path(__file__).parent / 'out'
OUT.mkdir(exist_ok=True)
F = 'Noto Sans CJK JP'

# 色（ヘッダ, 枠, 行の背景）
PAT = ('#5b8cc0', '#5b8cc0', '#f3f8fd')
REP = ('#c9772e', '#c9772e', '#fffaf3')
SEC = ('#d9935a', '#d9935a', '#fffdf9')
SUB = ('#e7b98c', '#d9a274', '#ffffff')
MST = ('#4c9a5a', '#4c9a5a', '#f4faf5')
AUD = ('#8a63b0', '#8a63b0', '#faf6fd')


def esc(s):
    return html.escape(s, quote=False).replace('&lt;BR/&gt;', '<BR/>')


def cls(name, title, rows, c, sub='', width=None):
    """UML のクラス風の HTML ラベル。rows = [(項目, 説明), ...]、項目が '—' なら区切り"""
    w = f' WIDTH="{width}"' if width else ''
    head = f'<TR><TD BGCOLOR="{c[0]}" COLSPAN="2" ALIGN="LEFT"{w}><FONT COLOR="white" POINT-SIZE="11"><B>{esc(title)}</B></FONT>'
    if sub:
        head += f'<FONT COLOR="white" POINT-SIZE="8.5">　{esc(sub)}</FONT>'
    head += '</TD></TR>'
    body = ''
    for k, v in rows:
        if k == '—':
            body += f'<TR><TD COLSPAN="2" BGCOLOR="{c[2]}" ALIGN="LEFT" HEIGHT="2"><FONT POINT-SIZE="7.5" COLOR="#7a6a5a">{esc(v)}</FONT></TD></TR>'
            continue
        body += (f'<TR><TD ALIGN="LEFT" BGCOLOR="{c[2]}"><FONT POINT-SIZE="9"><B>{esc(k)}</B></FONT></TD>'
                 f'<TD ALIGN="LEFT" BGCOLOR="{c[2]}"><FONT POINT-SIZE="8.5" COLOR="#3a4a52">{esc(v)}</FONT></TD></TR>')
    return (f'  {name} [shape=plain, label=<<TABLE BORDER="1.3" COLOR="{c[1]}" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" STYLE="rounded">'
            f'{head}{body}</TABLE>>];\n')


HDR = f"""digraph G {{
  graph [fontname="{F}", fontsize=12, bgcolor="transparent", pad=0.1, nodesep=0.2, ranksep=0.4, rankdir=LR, newrank=true];
  node [fontname="{F}"];
  edge [fontname="{F}", fontsize=9.5, color="#5d7b86", fontcolor="#33515c", penwidth=1.2, arrowsize=0.7];
"""


def has(a, b, label='', color='#c9772e', extra=''):
    lab = f', label="{label}"' if label else ''
    return f'  {a} -> {b} [dir=back, arrowtail=diamond, color="{color}"{lab}{extra}];\n'


# ---- A 患者とカテレポート
DOT_A = HDR.replace('rankdir=LR', 'rankdir=TB').replace('ranksep=0.4', 'ranksep=0.35') + cls('patient', 'Patient　患者', [
    ('id', '内部 ID（_id）'), ('patientId', '病院 ID（一意）'), ('name・kana', '氏名・フリガナ'),
    ('sex・birthDate', '性別・生年月日'), ('bloodType・rh', '血液型'),
    ('住所・連絡先', 'zip・address・phone・emergency'), ('insurance', '保険'),
    ('allergy', '造影剤・薬剤・ラテックス・ヨード'), ('infection', 'HBs・HCV・HIV・梅毒・MRSA'),
    ('primaryDoctor・ward', '主治医・病棟'), ('referral', '紹介元（病院・医師）'),
    ('dnar・病歴', 'pastHistory・familyHistory・notes'),
    ('admissions[ ]', '病歴総括（入退院・診断・要約）'), ('version', '同時更新の検知（サーバー）'),
    ('createdAt・updatedAt', '作成・更新日時')], PAT, 'patients・1 人 ＝ 1 文書') + \
    cls('report', 'CathReport　カテレポート', [
        ('id', '内部 ID（_id）'), ('patientRef', '→ Patient.id'),
        ('status', '入力中 ／ 確定'), ('verified', '照合済'),
        ('header', '施行日・Cine No・PCI No・受付番号<BR/>秘書確認・提出・QCA・登録者'),
        ('history[ ]', '登録履歴（at・by・action）追加のみ'),
        ('version', '同時更新の検知（サーバー）'), ('createdAt・updatedAt', '作成・更新日時'),
        ('—', '◆ 9 つのセクションを文書の中に持つ →')], REP, 'cath_reports・1 検査 ＝ 1 文書') + \
    cls('s_cath', 'cathRecord　カテ記録', [
        ('exam', '緊急度・目的・診断・アプローチ・造影剤・時刻'), ('doctors', '主治医・術者・助手・紹介医'),
        ('hemo', '圧（収縮/拡張/平均）・値'), ('labs', '入院時・CBC・内分泌・退院時・血ガス'),
        ('risk', 'DM・HT・HL・喫煙・既往・併存症'), ('complications', '合併症'),
        ('prognosis・body', '転帰・身長・体重')], SEC) + \
    cls('s_cag', 'cagLvg　CAG/LVG', [
        ('approach・catheters', 'アプローチ・カテーテル'),
        ('cag.segments', 'セグメントごとの所見（#1〜#15 等）'),
        ('cag.collaterals[ ]', '側副血行（最大 5）'), ('cag.grafts[ ]', 'グラフト（最大 4）'),
        ('cag.lesions', '病変枝数・LMT/LAD/LCX/RCA'), ('lvg', '左室造影・壁運動・AOG')], SEC) + \
    cls('s_pci', 'pci　PCI', [
        ('basic', '結果・合併症・Killip'), ('basic.guiding/micro/gw[ ]', 'ガイディング 5・マイクロ 4・GW 5'),
        ('lesions[ ]', '病変（最大 5）→ PciLesion'), ('jpci', 'J-PCI 登録項目（背景・術前・術後）'),
        ('risk', 'HBR・CREDO・ステント血栓・DAPT'), ('ami', 'AMI の時刻（発症〜Device）')], SEC) + \
    cls('lesion', 'PciLesion　病変', [
        ('target・targetSub', '標的セグメント（例 #6）'), ('success・type', '成否・病変タイプ'),
        ('morph・pre・post', '形態・術前/術後 QCA'), ('device.items[ ]', 'Device（最大 10）→ DeviceItem'),
        ('bif・cto', '分岐部・CTO'), ('comp・summary・ict', '合併症・まとめ・冠注')], SUB) + \
    cls('device', 'DeviceItem', [('category・name', '種類・名称'), ('size・length・pressure', 'サイズ・長さ・圧')], SUB) + \
    cls('s_piv', 'pressureIvus　Pressure/IVUS', [
        ('pressure[ ]', '圧ワイヤー（最大 5）→ PressureCol'), ('lesions[ ]', 'IVUS（同じ番号 N と対）')], SEC) + \
    cls('pcol', 'PressureCol', [('lesion', '病変名（例 LAD#6）'), ('metrics・qca', 'FFR 等・QCA 値')], SUB) + \
    cls('s_img', 'images[ ]　画像', [('category・view', '種類・方向'), ('lesion', '対象病変（候補 = target）'),
                                   ('dataUrl', '画像本体（監査の差分から除外）'), ('keyImage', '代表画像')], SEC) + \
    cls('s_pcps', 'pcps　PCPS', [('時刻', '心停止〜開始'), ('detail', '送脱血・流量・離脱・転帰')], SEC) + \
    cls('s_conf', 'conference　カンファレンス', [('方針・疾患', 'NYHA・CCS・経過'), ('検査', 'シンチ・MDCT・UCG・負荷心電図'),
                                             ('prevPci[ ]・dischargeRx[ ]', '当院 PCI 歴・退院処方')], SEC) + \
    cls('s_mace', 'mace[ ]　MACE', [('（最大 5）', '死亡・ACS・脳卒中・心不全<BR/>出血・血行再建・その他')], SEC) + \
    cls('s_re', 'restudy　Restudy', [('date・interval', '再検日・間隔'), ('lesions[ ]', '前回 PCI 病変から複写した再評価')], SEC) + \
    '  patient -> report [label="1 対 多\\npatientRef", arrowhead=crow, penwidth=2, color="#33515c"];\n  {rank=same; patient; report;}\n' + \
    ''.join(has('report', k) for k in ['s_cath', 's_cag', 's_pci', 's_piv']) + \
    ''.join(has('report', k, extra=', minlen=2') for k in ['s_img', 's_pcps']) + \
    ''.join(has('report', k, extra=', minlen=3') for k in ['s_conf', 's_mace', 's_re']) + \
    '  {rank=same; s_cath; s_cag; s_pci; s_piv;}\n  {rank=same; s_img; s_pcps; lesion; pcol;}\n  {rank=same; s_conf; s_mace; s_re; device;}\n' + \
    has('s_pci', 'lesion', '0..5') + has('lesion', 'device', '0..10') + has('s_piv', 'pcol', '0..5') + """
  edge [style=dashed, color="#b0392b", fontcolor="#b0392b", constraint=false, penwidth=1.3];
  s_cag -> lesion [label="候補：CAG セグメント"];
  lesion -> pcol [label="名前の一致（QCA 取得）"];
  lesion -> s_img [label="候補"];
  lesion -> s_re [label="前回 PCI から複写"];
}
"""

# ---- B マスタ・選択値マスタ
DOT_B = HDR + cls('masters', 'Masters　マスタ', [('doctors[ ]', '医師'), ('devices[ ]', 'Device（種類・名称）'), ('hospitals[ ]', '紹介病院')], MST, 'masters・1 文書') + \
    cls('optcat', 'OptionCategory　選択値マスタ', [('code', 'カテゴリコード（_id）'), ('name・screen', '名称・使う画面'),
        ('editable', 'false ＝ 標準の分類'), ('items[ ]', '選択値 → OptionItem'), ('version', '同時更新の検知')], MST, 'option_categories・40 件') + \
    cls('optitem', 'OptionItem', [('code', '保存する値'), ('label・labels', '表示名（言語別）'), ('sortOrder・active', '並び順・使用')], MST) + \
    cls('opthist', 'option_category_history', [('（保存のたび 1 件）', '変更前の内容')], MST) + \
    has('optcat', 'optitem', '0..500', '#4c9a5a') + """
  optcat -> opthist [style=dashed, label="変更前を保存", color="#4c9a5a"];
  {rank=same; masters; optcat;}
}
"""

# ---- C 認証・監査
DOT_C = HDR + cls('user', 'AuthUser　利用者', [('username・displayName', 'ID・表示名'), ('roles[ ]', 'admin・doctor・secretary・viewer'),
        ('password', 'PBKDF2 のハッシュ'), ('disabled', '無効化')], AUD, 'users.json（ファイル）') + \
    cls('audit', 'AuditEntry　監査ログ', [('at・username・ip', '日時・利用者・接続元'), ('action', '15 種（LOGIN・VIEW_・CREATE_ 等）'),
        ('targetType・targetId', '対象（患者・レポート等）'), ('detail', '状態の変化など'),
        ('changes[ ]', '変わった項目 → AuditChange')], AUD, 'audit_log・追記のみ') + \
    cls('achg', 'AuditChange', [('path', '項目のパス'), ('before・after', '変更前・変更後')], AUD) + \
    has('audit', 'achg', '0..1000', '#8a63b0') + """
  user -> audit [style=dotted, color="#8a63b0", fontcolor="#6b4590", label="username"];
  {rank=same; user; audit;}
}
"""


def svg_of(name, dot):
    (OUT / f'{name}.dot').write_text(dot, encoding='utf-8')
    subprocess.run(['dot', '-Tsvg', '-o', str(OUT / f'{name}.svg'), str(OUT / f'{name}.dot')], check=True)
    t = (OUT / f'{name}.svg').read_text(encoding='utf-8')
    return t[t.index('<svg'):]


svg_a, svg_b, svg_c = svg_of('dm_a', DOT_A), svg_of('dm_b', DOT_B), svg_of('dm_c', DOT_C)

CSS = f'''
@page {{ size: A3 landscape; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; font-family: "{F}", sans-serif; color: #22343c; }}
.page {{ width: 420mm; height: 297mm; padding: 11mm 13mm 8mm; display: flex; flex-direction: column; overflow: hidden; }}
.hd {{ display: flex; align-items: flex-end; justify-content: space-between; border-bottom: 2.5px solid #1f3b57; padding-bottom: 2.5mm; margin-bottom: 4mm; }}
.hd h1 {{ margin: 0; font-size: 22pt; color: #1f3b57; letter-spacing: .04em; }}
.hd .sub {{ font-size: 10.5pt; color: #4a5d66; margin-top: 1mm; }}
.hd .meta {{ text-align: right; font-size: 9pt; color: #5c6e76; line-height: 1.5; }}
.body {{ flex: 1; min-height: 0; display: flex; gap: 5mm; }}
.fig {{ flex: 1; min-height: 0; min-width: 0; display: flex; align-items: center; justify-content: center; }}
.fig svg {{ width: 100%; height: 100%; }}
.left {{ flex: 1; min-width: 0; display: grid; grid-template-rows: 2.35fr 1fr; gap: 3.5mm; }}
.bot {{ min-height: 0; display: grid; grid-template-columns: 1.25fr 1fr; gap: 4mm; }}
.panel {{ min-height: 0; border: 1px solid #c5d1d6; border-radius: 2mm; padding: 1.5mm 3mm 2mm; display: flex; flex-direction: column; }}
.panel h2 {{ margin: 0 0 .5mm; font-size: 11pt; color: #1f3b57; }}
.panel .note {{ font-size: 8pt; color: #4a5d66; }}
.side {{ width: 86mm; flex: none; font-size: 8.8pt; line-height: 1.5; display: flex; flex-direction: column; gap: 3mm; }}
.box {{ border: 1px solid #c5d1d6; border-radius: 2mm; padding: 2.5mm 3.5mm; background: #fbfcfd; }}
.box h3 {{ margin: 0 0 1.2mm; font-size: 10.5pt; color: #1f3b57; }}
.box ul {{ margin: 0; padding-left: 4.5mm; }}
.box li {{ margin: .3mm 0; }}
.lg {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1mm 3mm; }}
.lg span {{ display: inline-flex; align-items: center; gap: 1.5mm; }}
.sw {{ display: inline-block; width: 6mm; height: 3.5mm; border-radius: .8mm; }}
.ln {{ display: inline-block; width: 8mm; }}
table.t {{ border-collapse: collapse; width: 100%; font-size: 8.3pt; }}
table.t td, table.t th {{ border: 1px solid #d5dde0; padding: .6mm 1.5mm; text-align: left; }}
table.t th {{ background: #eef3f5; font-weight: 700; }}
table.t td.n {{ text-align: right; }}
.ft {{ margin-top: 2.5mm; font-size: 8pt; color: #7a8a91; display: flex; justify-content: space-between; }}
'''

side = '''<div class="side">
  <div class="box"><h3>凡例</h3><div class="lg">
    <span><i class="sw" style="background:#5b8cc0"></i>患者</span>
    <span><i class="sw" style="background:#c9772e"></i>レポート（管理情報）</span>
    <span><i class="sw" style="background:#d9935a"></i>セクション</span>
    <span><i class="sw" style="background:#e7b98c"></i>セクション内の繰り返し</span>
    <span><i class="sw" style="background:#4c9a5a"></i>マスタ・選択値</span>
    <span><i class="sw" style="background:#8a63b0"></i>認証・監査</span>
    <span><i class="ln" style="border-top:2px solid #c9772e"></i>◆ 文書に含む</span>
    <span><i class="ln" style="border-top:2px solid #33515c"></i>1 対 多（参照）</span>
    <span><i class="ln" style="border-top:2px dashed #b0392b"></i>病変のつながり</span>
    <span><i class="ln" style="border-top:2px dotted #4c9a5a"></i>値・コードで参照</span>
  </div><div style="margin-top:1mm">[ ] は配列（繰り返し）。数字は件数の範囲。</div></div>

  <div class="box"><h3>データの持ち方</h3><ul>
    <li>MongoDB の文書型。<b>1 検査 ＝ 1 文書</b>（9 セクションを丸ごと含む）</li>
    <li>コレクション：patients・cath_reports・masters・option_categories（＋history）・audit_log。利用者は users.json</li>
    <li>患者は別の文書。レポートは <b>patientRef</b> で患者を指す（1 人に複数の検査）</li>
    <li>保存・確定・同時更新の検知（version）は文書の単位</li>
    <li>選択肢は<b>コード</b>で保存し、表示名は選択値マスタと言語で決める</li>
    <li>BSA・BMI・手技時間などの算出値は保存しない（表示時に計算）</li>
    <li>読込時に既定値と合わせて整える（古い形式も移行不要）</li></ul></div>

  <div class="box"><h3>繰り返し項目の最大数（LIST_MAX）</h3>
    <table class="t"><tr><th>項目</th><th>最大</th><th>項目</th><th>最大</th></tr>
      <tr><td>側副血行</td><td class="n">5</td><td>病変（PCI）</td><td class="n">5</td></tr>
      <tr><td>グラフト</td><td class="n">4</td><td>Device（病変ごと）</td><td class="n">10</td></tr>
      <tr><td>ガイディング</td><td class="n">5</td><td>Pressure/IVUS</td><td class="n">5</td></tr>
      <tr><td>マイクロ</td><td class="n">4</td><td>MACE</td><td class="n">5</td></tr>
      <tr><td>GW</td><td class="n">5</td><td></td><td></td></tr></table>
    <div style="margin-top:1mm;font-size:8pt;color:#5c6e76">上限は画面で守る（サーバーは件数を検査しない）。</div></div>

  <div class="box"><h3>病変のつながり（共通の ID は無い）</h3><ul>
    <li><b>同一</b>：pci.lesions[i] は PCI の全タブで同じ病変</li>
    <li><b>同じ番号</b>：pressure[N] と IVUS lesions[N] は対</li>
    <li><b>名前の一致</b>：target と PressureCol.lesion（QCA 取得）、画像の lesion</li>
    <li><b>複写</b>：Restudy は前回 PCI の病変を写す</li></ul></div>

</div>'''

page = f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>データモデル構成図</title><style>{CSS}</style></head><body>
<div class="page">
  <div class="hd"><div><h1>データモデル構成図</h1><div class="sub">患者・カテレポート（9 セクション）・マスタ・選択値マスタ・利用者・監査ログの構成と関係</div></div>
    <div class="meta">心カテーテルレポートシステム（cate-report）<br>DM-01　作成日 2026-12-01<br>ソース：frontend/src/types/model.ts・model/defaults.ts ほか</div></div>
  <div class="body"><div class="left">
    <div class="panel"><h2>A．患者とカテレポート（1 検査 ＝ 1 文書・9 セクション）</h2><div class="fig">{svg_a}</div></div>
    <div class="bot">
      <div class="panel"><h2>B．マスタ・選択値マスタ</h2><div class="fig">{svg_b}</div>
        <div class="note">レポートには選択値の<b>コード</b>、マスタの医師・病院などは<b>名前</b>で保存（キーで結ばない）。</div></div>
      <div class="panel"><h2>C．利用者・監査ログ</h2><div class="fig">{svg_c}</div>
        <div class="note">targetType・targetId で患者・レポート・マスタ・選択値を指す。変わった項目を 1 件ずつ記録。</div></div>
    </div></div>{side}</div>
  <div class="ft"><span>主な項目のみ記載（全項目は 1,148）。型の定義は frontend/src/types/model.ts。</span><span>A3 横</span></div>
</div></body></html>'''
hp = OUT / 'dm.html'
hp.write_text(page, encoding='utf-8')
pdf = OUT / 'データモデル構成図_A3.pdf'
subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                f'--print-to-pdf={pdf}', hp.as_uri()], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
print(pdf)
