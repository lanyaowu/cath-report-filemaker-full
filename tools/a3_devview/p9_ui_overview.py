"""DV-UI 心カテレポート 全体の UI 仕様（A3 横・1 枚）"""
import pathlib
import common
from common import page, to_pdf

common.DATE = '2026-12-03'
P = pathlib.Path(__file__).resolve().parent / 'png_a3ui'


def img(n, st=''):
    return f'<img src="{(P / n).as_uri()}" style="{st}">'


RC = {'A': '#c62828', 'B': '#1565c0', 'C': '#6a1b9a', 'D': '#00838f', 'E': '#5d4037', 'F': '#2e7d32', 'G': '#ef6c00', 'H': '#283593'}


def rb(k):
    return f'<span class="rb" style="background:{RC[k]}">{k}</span>'


REG = [
    ('A', 'トップバー（高さ 35px）', '一覧／新規作成／検索／全レコード｜登録者｜保存先（Local・Remote DB）／マスタ・選択値・監査ログ（管理者）／🖨 検査報告書／言語／利用者・ログアウト｜<b>保存</b>（未保存は赤「保存 ●」が点滅、Ctrl+S）'),
    ('B', 'サイドメニュー（幅 150px）', '12 画面。表示中は青地＋左の線、入力がある画面は<b>黄色の文字</b>、レコード未選択では押せない。表示中の画面に 🗑（入力のクリア）'),
    ('C', '状態', '「未照合／照合済」と「入力中／確定」のボタン（医師・管理者）。確定のとき<b>確定前の確認</b>。新規は「新規（未保存）」'),
    ('D', 'レコード移動', 'レコード番号・該当件数と |◀ ◀ ▶ ▶|（一覧の絞り込み結果の中を移動）'),
    ('E', 'レポート登録履歴', '「🔍 項目ごとの変更履歴」と、保存・作成の履歴（日時・人・操作）'),
    ('F', '患者属性ヘッダ', '施行日・ID・Cine.No・PCI.No・氏名・性別・生年月日・年齢（施行日時点）・フリガナ・秘書入力確認・AccessionNo。全画面で共通'),
    ('G', 'カテ履歴（幅 340px）', '同じ患者のレポート（日付・検査項目・緊急）。クリックで切替'),
    ('H', '作業面', 'パネル（見出しの色 3 系統）とタブ。画面の最小幅 960px、はみ出しは横スクロール。確定・閲覧のみは上に 🔒 の帯'),
]
reg_rows = ''.join(f'<tr><td class="c">{rb(k)}</td><td class="nw"><b>{a}</b></td><td>{b}</td></tr>' for k, a, b in REG)

col1 = f'''
<div class="box"><h3>① 画面の骨格（全画面で共通）<span class="note">例：カテ記録</span></h3>
<div class="fig1">{img('skeleton.png', 'width:100%')}</div>
<table class="t reg">{reg_rows}</table></div>
<div class="box"><h3>② 保存と画面移動の決まり</h3>
<div class="flow">
<div class="fl"><div class="st">1</div><div><b>入力すると保存ボタンが赤</b>「保存 ●」（1.6 秒周期で点滅）。Ctrl+S でも保存{img('c_dirty.png', 'width:100%;margin-top:.8mm')}</div></div>
<div class="fl"><div class="st">2</div><div><b>未保存のまま画面を移ると確認</b>。「取消」＝変更を捨てて移動、「キャンセル」＝留まる{img('c_guard.png', 'width:100%;margin-top:.8mm')}</div></div>
<div class="fl"><div class="st">3</div><div><b>キャンセル後、変更した欄を黄色</b>で示す（変更しただけでは黄色にならない）{img('c_changed.png', 'width:100%;margin-top:.8mm')}</div></div>
<div class="fl"><div class="st">4</div><div><b>確定前の確認</b>：未入力と自動判定との違いを一覧。警告のみで「このまま確定する」も可。確定後は全項目ロック{img('c_confirm.png', 'width:100%;margin-top:.8mm')}</div></div>
</div></div>'''

SC = [
    ('login', 'ログイン', 'ユーザー名・パスワード・言語。5 回失敗で 15 分ロック'),
    ('list', '一覧', '期間・キーワード・状態で絞り込み、一覧印刷。施行日〜照合の列、開く・削除'),
    ('patient', '患者情報入力', '基本情報・緊急連絡先・主治医・アレルギー・感染症・既往歴・この患者のカテレポート'),
    ('cath', 'カテ記録', '検査情報・主治医等・Hemodynamics・転帰。検査値は 4 タブ（入院時はさらに 3 タブ）'),
    ('cag', 'CAG/LVG', 'タブ CAG・LVG。カテーテル、区域表、病変枝数、過去からコピー'),
    ('restudy', 'Restudy', '前回 PCI 病変を取込、病変ごとの今回の評価（最大 5）'),
    ('pci', 'PCI', 'タブ 10：基本・病変形態・Device・Bif/CTO・Complication・J-PCI（▶ 付き）・出血・血栓リスク・AMI・検索用・参考資料'),
    ('piv', 'Pressure/IVUS', 'Pressure Wire ＋ Lesion 1〜5（病変の追加で列とタブが連動）'),
    ('images', '画像', '画像一覧（サムネイル）と画像情報、拡大表示'),
    ('pcps', 'PCPS', '時刻・計算時間・PCPS 詳細、時間経過シート'),
    ('conf', 'カンファレンス', 'タブ 9：基本・血行動態・危険因子／Previous PCI／Scintigram／MDCT／UCG／Treadmill・処方／臨床診断・感染症／既往歴・経過／退院時処方'),
    ('mace', 'MACE', 'MACE 1〜5（タブを追加・削除）。イベントと日付、経過日数'),
    ('stats', '集計', '一覧の絞り込みで KPI 8 つと月別・疾病別・検査項目別のグラフ'),
    ('print', '検査報告書', 'A4 の印刷プレビュー。空の欄は印刷しない'),
]
cards = ''.join(f'<div class="sc">{img("tn_" + f + ".png")}<div class="sn"><b>{t}</b>{d}</div></div>' for f, t, d in SC)
DLG = [
    ('新規作成', 'トップバー', '既存患者を検索して選択、または新規患者で作成（編集権限）'),
    ('保存先の切替', 'トップバー', 'Local Storage／Remote DB と URL'),
    ('マスタ', 'トップバー', '術者・医師、紹介病院、デバイスの編集（管理者）'),
    ('選択値マスタ', 'トップバー', '40 カテゴリの選択肢の編集・使用停止（管理者）'),
    ('監査ログ', 'トップバー', '誰が・いつ・何を、の検索（管理者）'),
    ('項目ごとの変更履歴', 'サイドメニュー E', 'レポートの項目ごとの変更前→後'),
    ('確定前の確認', 'サイドメニュー C', '未入力・自動判定との違い（警告のみ）'),
    ('画面移動の確認', '移動のとき', '取消／キャンセル'),
    ('時間経過シート', 'AMI・PCPS', '時点の線図と経過時間、印刷'),
]
dlg = ''.join(f'<tr><td class="nw"><b>{a}</b></td><td class="nw">{b}</td><td>{c}</td></tr>' for a, b, c in DLG)
col2 = f'''<div class="box"><h3>③ 画面の一覧（サイドメニューの順）</h3><div class="scg">{cards}</div></div>
<div class="box"><h3>④ ダイアログ</h3><table class="t">{dlg}</table>
<p class="muted">ダイアログは紺の見出し、Esc・× で閉じる。完了はトースト（緑 2.2 秒）、エラーは赤 5 秒（右下）</p></div>'''


def sw(c, n, d='', st=''):
    return f'<div class="sw"><i style="background:{c};{st}"></i><span><b>{n}</b> {d}</span></div>'


base = ''.join([sw('#1f3b57', 'ナビ', '#1f3b57'), sw('#2f6fb0', 'アクセント', '#2f6fb0'), sw('#e8edf3', '背景', '#e8edf3'), sw('#ffffff', '作業面', '#fff', 'border:1px solid #c3ccd7'),
                sw('#e7eef6', '見出し', '#e7eef6'), sw('#c3ccd7', '罫線', '#c3ccd7'), sw('#1b2633', '文字', '#1b2633'), sw('#66727f', '補足の文字', '#66727f')])
mean = ''.join([sw('#ffc9cf', '基準外', '検査値・圧指標'), sw('#ffb3d1', '必須の未入力', 'ID・氏名・施行日'), sw('#ffd6f2', '有意狭窄', 'CAG 75〜100%'),
                sw('#fff59d', '変更', '確認でキャンセル後'), sw('#d93025', '未保存', '保存ボタン'), sw('#ffd77a', '入力あり', 'メニューの文字'),
                sw('#e8f0f6', '参照', '別画面で編集', 'border:1px dashed #8fa9bd'), sw('#eef2f6', '計算・読取専用', '', 'border:1px solid #c8d1db'),
                sw('#2e7d32', '成功', 'トースト'), sw('#c62828', 'エラー・緊急', '')])

ST = [
    ('通常', '', '120'), ('必須の未入力', 'background:#ffb3d1', ''), ('変更（黄）', 'background:#fff59d;outline:1px solid #e0c200', '160'),
    ('基準外', 'background:#ffc9cf', '252'), ('参照のみ', 'background:#e8f0f6;border:1px dashed #8fa9bd;color:#2a4558', '85'),
    ('計算', 'background:#eef2f6;border-color:#c8d1db', '1.86'), ('フォーカス', 'background:#f6faff;outline:2px solid #2f7fd1', '|'),
]
states = ''.join(f'<div class="st2"><span class="inp" style="{s}">{v}</span><span>{n}</span></div>' for n, s, v in ST)

PARTS = [
    ('TextF', '文字・数値（単位つき可）。数値も type=text'), ('SelectF', '選択（選択値マスタから）'), ('RadioF', '択一（− ＋ 不明／有 無 不明 など）'),
    ('CheckF', 'チェック'), ('TextAreaF', '複数行'), ('DateTimeF', '日付＋時刻（ブラウザ標準）'), ('TripleF', '収縮期／拡張期／平均の 3 値'),
    ('Calc', '計算値の表示（灰色・読取専用）'), ('RefLink', '参照欄の「〇〇で編集 →」'), ('AddRow / DelRow', '繰り返し行の追加・削除（最大数あり）'),
    ('Panel / Tabs', '見出し 3 系統の色。入力のあるタブは茶色の文字、▶ 付きタブあり'), ('Btn', '通常・主（青）・保存・未保存（赤）・削除（赤系）'),
]
parts = ''.join(f'<tr><td class="nw"><code>{a}</code></td><td>{b}</td></tr>' for a, b in PARTS)

ROLE = [('閲覧・印刷', '○', '○', '○', '○'), ('入力・保存・新規作成', '○', '○', '○', '－'), ('確定・照合', '○', '○', '－', '－'),
        ('レポートの削除', '○', '○', '－', '－'), ('マスタ・選択値・監査ログ', '○', '－', '－', '－')]
roles = ''.join(f'<tr><td>{a}</td>' + ''.join(f'<td class="c">{x}</td>' for x in r) + '</tr>' for a, *r in ROLE)

col3 = f'''<div class="box"><h3>⑤ 配色（電子カルテ風：紺・青・白）</h3>
<h4>基調</h4><div class="sws">{base}</div><h4>意味の色（配色を変えても変えない）</h4><div class="sws">{mean}</div>
<p class="muted">文字 12px（Meiryo UI ほか）・入力欄の高さ 22px・ラベル右寄せの高密度グリッド</p></div>
<div class="box"><h3>⑥ 入力欄の状態</h3><div class="sts">{states}</div>
<p class="muted">参照欄はマウスを乗せると「参照のみ：〇〇画面で編集します」。確定済みは全欄が読取専用</p></div>
<div class="box"><h3>⑦ 入力部品（form/fields.tsx ほか）</h3><table class="t">{parts}</table>
<p class="muted">部品は保存先のパス（例 <code>report.cathRecord.body.height</code>）を指定するだけで、値・必須・変更・参照・ロックを自動で表示</p></div>
<div class="box"><h3>⑧ 役割と画面</h3><table class="t"><tr><th>操作</th><th>管理者</th><th>医師</th><th>秘書</th><th>閲覧</th></tr>{roles}</table>
<p class="muted">権限の無いボタンは灰色（理由は title）。最終の判断はサーバー</p></div>
<div class="box"><h3>⑨ その他</h3><ul>
<li>表示言語：日本語・English・中文（トップバー）。報告書は保存値のまま印刷</li>
<li>キー：Ctrl+S 保存、Esc ダイアログを閉じる</li>
<li>改善の提案は「UI 改善提案書（47 件）」を参照</li></ul></div>'''

body = f'<div class="wrap"><div class="c1">{col1}</div><div class="c2">{col2}</div><div class="c3">{col3}</div></div>'
css = '''
.wrap { display: grid; grid-template-columns: 150mm 1fr 98mm; gap: 3.5mm; height: 100%; }
.c1, .c2, .c3 { display: flex; flex-direction: column; gap: 2.4mm; min-height: 0; }
.box { padding: 1.8mm 2.4mm; }
.box h3 { font-size: 10pt; display: flex; align-items: baseline; gap: 2mm; }
.box h3 .note { font-size: 7.4pt; color: #5c6e76; font-weight: 400; }
.box h4 { font-size: 8pt !important; margin: 1mm 0 .6mm !important; }
.box p, .box li { font-size: 7.4pt !important; line-height: 1.4 !important; }
.muted { margin-top: .8mm !important; }
.fig1 img { border: 1px solid #c9cfe0; display: block; }
table.t { font-size: 7.2pt; }
table.t td, table.t th { padding: .35mm 1.2mm; line-height: 1.32; }
table.reg { margin-top: 1.2mm; }
.nw { white-space: nowrap; }
.rb { display: inline-block; width: 4.6mm; height: 4.6mm; line-height: 4.6mm; border-radius: 50%; color: #fff; font-weight: 700; font-size: 7.4pt; text-align: center; }
.flow { display: grid; grid-template-columns: 1fr 1fr; gap: 1.6mm 2.4mm; }
.fl { display: grid; grid-template-columns: 5mm 1fr; gap: 1.2mm; font-size: 7.3pt; line-height: 1.38; }
.fl img { border: 1px solid #c9cfe0; display: block; }
.st { width: 5mm; height: 5mm; border-radius: 50%; background: #283593; color: #fff; font-weight: 700; font-size: 8pt; text-align: center; line-height: 5mm; }
.scg { display: grid; grid-template-columns: 1fr 1fr; gap: 1.6mm 2mm; }
.sc { display: grid; grid-template-columns: 34mm 1fr; gap: 1.4mm; align-items: start; }
.sc img { width: 34mm; border: 1px solid #c9cfe0; display: block; }
.sn { font-size: 6.9pt; line-height: 1.32; color: #263238; }
.sn b { display: block; font-size: 8.2pt; color: #1a237e; margin-bottom: .2mm; }
.sws { display: grid; grid-template-columns: 1fr 1fr; gap: .6mm 2mm; }
.sw { display: flex; align-items: center; gap: 1.2mm; font-size: 6.9pt; line-height: 1.2; }
.sw i { width: 7mm; height: 3.6mm; border-radius: .6mm; flex-shrink: 0; }
.sts { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1mm 1.6mm; }
.st2 { display: flex; flex-direction: column; align-items: flex-start; gap: .3mm; font-size: 6.8pt; }
.st2 .inp { display: inline-block; width: 15mm; height: 4.4mm; line-height: 4.4mm; border: 1px solid #a6b2bf; border-radius: .6mm; text-align: right; padding: 0 1mm; font-size: 7.2pt; background: #fff; }
.c3 table.t td:first-child { white-space: nowrap; }
'''
html = page('心カテレポート 全体の UI 仕様', '画面の骨格・操作の決まり・12 画面とダイアログ・配色・入力欄の状態・部品・役割を 1 枚で',
            'DV-UI', body, 'ソース：frontend/src（styles.css・components/layout・form/fields.tsx・state/screens.ts・auth/permissions.ts）。画面はレビュー用デモ（1600×900、医師でログイン、サンプル患者）', css)
print(to_pdf('09_全体のUI仕様_開発者', html))
