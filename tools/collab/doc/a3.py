"""A3 横 18-1〜18-3 共同作業（同時編集）の概要"""
import sys
from dc import *
import dg, facts

OK = '<span class="yes">○</span>'; NO = '<span class="no">×</span>'; TR = '<b style="color:#ef6c00">△</b>'
EX = '''
.cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.6mm; }
.cards div { border: 1px solid #c5cae9; border-top: 2.5px solid #3949ab; border-radius: 1.5mm; padding: 1.2mm 1.8mm; font-size: 8.4pt; line-height: 1.4; background: #fafbff; }
.cards b { display: block; color: #1a237e; font-size: 9.4pt; }
.steps { counter-reset: s; }
.sb { display: grid; grid-template-columns: repeat(4, 1fr); gap: 2mm; }
.sb figure { margin: 0; border: 1px solid #c9cfe0; border-radius: 1.5mm; padding: 1mm; background: #fff; display: flex; flex-direction: column; }
.sb.fx img { height: 35mm; object-fit: contain; background: #f5f6fb; }
.sb.fl img { height: 43mm; object-fit: contain; background: #f5f6fb; }
.dgh svg { height: 78mm !important; width: 100% !important; }
.sb figcaption { font-size: 7.9pt; line-height: 1.35; margin-top: .8mm; }
.sb figcaption b { color: #b3261e; }
.n { display: inline-block; background: #283593; color: #fff; border-radius: 50%; width: 4.6mm; height: 4.6mm; text-align: center; font-size: 7.4pt; line-height: 4.6mm; font-weight: 700; margin-right: 1mm; }
.mg { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1.5mm; font-size: 8pt; text-align: center; }
.mg div { border: 1px solid #c5cae9; border-radius: 1.2mm; padding: 1mm; background: #fff; }
.mg .r { background: #ffebee; border-color: #e57373; } .mg .g { background: #e8f5e9; border-color: #81c784; }
'''

def tblc(head, rows, cls='', w=None):
    cg = '<colgroup>' + ''.join(f'<col style="width:{x}">' if x else '<col>' for x in w) + '</colgroup>' if w else ''
    h = ''.join(f'<th>{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="t {cls}">{cg}<tr>{h}</tr>{b}</table>'

# ================================================================ 18-1
def p1():
    S1 = dg.seq_s1().replace('<svg', '<svg style="height:138mm;width:auto;max-width:100%"', 1)
    cards = '<div class="cards">' + ''.join(f'<div><b>{t}</b>{d}</div>' for t, d in [
        ('1 検査 ＝ 1 文書', '9 セクションを含むレポートを丸ごと保存・置換'),
        ('楽観ロック（version）', '読んだ時の版と違えば 409。先に保存した人が勝つ'),
        ('マージしない', '別の項目でも後の人は 409 → 読み直して入れ直す'),
        ('編集ロックは無い', '誰が開いているかサーバーは知らない'),
        ('確定ロックはある', '確定中は内容変更不可（状態・照合・登録者・履歴追加のみ）'),
        ('通知は無い', '他人の保存は開き直すまで見えない。一覧も自動更新なし')]) + '</div>'
    c1 = box('① 要点', cards) + box('② 仕組み（構成）', f'<div class="dg">{dg.arch()}</div><p class="muted">各端末は開いた時の写し（draft）を編集し、保存のときだけ文書全体と version を送る。サーバーは版を 2 段で照合（③・⑤）。</p>') + \
        box('③ 置き場所', tblc(['場所', '内容', '他の端末'], [
            ['サーバー', '患者・レポート・マスタ・選択値・監査ログ', '共有（保存時点で）'],
            ['画面（AppContext）', 'draft・original（version つき）・一覧', '端末ごと。保存・ログイン時に一覧を取り直す'],
            ['Local Storage 版', '全データ', '同じブラウザ内のみ（版の照合なし）']], w=['24mm', None, '42mm'])) + \
        box('⑩ 制約と改善案', '<ul>' + ''.join(f'<li>{x}</li>' for x in [
            '<b>マージなし・読み直し操作なし</b> → 409 時に「最新を読み、自分の変更を重ねる」（三方向マージ）／項目単位保存（PATCH）',
            '<b>編集中が見えない・通知なし</b> → ソフトロック（編集中の表示）・version の定期確認',
            '<b>削除後の保存で復活</b> → 論理削除＋If-Match。<b>患者とレポートが別保存</b> → トランザクション',
            '<b>保存中の状態なし</b>（連打で自分と衝突）→ 保存中はボタン無効',
            '<b>マスタ後勝ち・同時新規 500</b> → version 追加・重複を 409 に']) + '</ul>', 'warn')
    c2 = box('④ データごとの同時更新', tblc(['データ', '検知', '検知したら', '注意'], [
        ['レポート', f'{OK} version 2 段', '409', '別の項目でも 409'],
        ['患者', f'{OK} version 2 段', '409', '別レポートの人とも衝突'],
        ['選択値マスタ', f'{OK} version 2 段', '409', '管理者のみ・履歴あり'],
        ['マスタ', f'{NO} なし', '—', '<b>後勝ち</b>（先の変更が消える）'],
        ['レポート削除', f'{TR} 版は見ない', '確定済みのみ 409', '<b>後の保存で復活</b>'],
        ['新規患者', f'{TR} 患者 ID 重複', '409（同時は 500）', '一意索引'],
        ['監査ログ', '—', '—', '追記のみ']], w=['20mm', '25mm', '24mm', None])) + \
        box('⑤ 保存時にサーバーが確かめる順番（PUT /reports/:id）', tblc(['#', '確認', '断ると'], [
            ['1', '認証（トークン）', '401'], ['2', '必須・患者の存在', '400'], ['3', '編集の権限 edit', '403'],
            ['4', '<b>version の照合</b>（checkVersion）', '<b>409</b> 他の端末で更新されています'],
            ['5', '確定 confirm・照合 verify の権限', '403'], ['6', '確定ロック', '409 確定済みのため編集できません'],
            ['7', '登録履歴（追加のみ）', '409'], ['8', '<b>条件付き置換</b> replaceOne(_id＋version)', '<b>409</b>（4 と同じ文言）'],
            ['9', '監査ログ（成功時のみ）', '—']], w=['5mm', None, '58mm']) + '<p class="muted">version の照合が確定ロックより先 → 他人が確定した直後の古い保存は「他の端末で更新」。</p>') + \
        box('⑥ ロックの有無', tblc(['種類', '有無', '内容'], [
            ['編集ロック（悲観）', f'{NO}', '開いた人を記録しない。何人でも同時に入力できる'],
            ['楽観ロック（version）', f'{OK}', '保存時に版を照合。後の人を 409'],
            ['確定ロック', f'{OK}', 'status＝確定 の間は内容変更不可。医師・管理者が解除'],
            ['照合', f'{TR}', 'ロックではない（切替に verify 権限）'],
            ['ログイン失敗', f'{OK}', '5 回で 15 分（同時編集とは無関係）']], w=['30mm', '9mm', None])) + \
        box('⑦ 権限と同時編集', tblc(['操作', '管理', '医師', '秘書', '閲覧', '同時編集では'], [
            ['開く', '○', '○', '○', '○', '何人でも'], ['保存', '○', '○', '○', '－', '後の人 409／閲覧 403（版より先）'],
            ['確定・解除', '○', '○', '－', '－', '確定で他の人の保存が全部止まる'], ['照合', '○', '○', '－', '－', '確定中も可'],
            ['削除', '○', '○', '－', '－', '開いている人がいても可'], ['マスタ・選択値', '○', '－', '－', '－', '選択値は版あり・マスタは後勝ち']],
            w=['20mm', '10mm', '10mm', '10mm', '10mm', None]))
    c3 = box('⑧ 代表的な場面：別の項目を順に保存', f'<div class="dg" style="height:138mm;display:flex;justify-content:center">{S1}</div>') + \
box('⑨ 実行で確かめた結果（BackEnd 12 通り・画面 9 通り）', tblc(['#', '場面', '結果'], [
            ['S1', '同じレポートの別の項目を順に保存', '先 200／後 <b>409</b>。読み直して入れ直すと両方残る'],
            ['S2', '同じ版でほぼ同時に保存', '片方 200／片方 409（2 段目で検出）'],
            ['S4', '医師が確定 → 秘書が古い版で保存', '409「他の端末で更新」→ 開き直すと 409「確定済み」'],
            ['S5', '削除 → 開いていた人が保存', '<b>新規として復活</b>・登録履歴の記録者が全部書き換わる'],
            ['S7', '患者 200・レポート 409 → 再保存', '<b>自分と</b>患者で 409'],
            ['S8', '同じ患者 ID を同時に新規登録', '片方 500（一意索引）'],
            ['S9', 'マスタを 2 人が保存', '<b>後勝ち</b>（先の変更が消える）'],
            ['F8', '保存ボタンの連打', '2 回目 409。エラーは後の「保存しました」に隠れる'],
            ['F9', 'Local 版・同じブラウザの 2 タブ', '両方成功し先の変更が消える']], w=['7mm', '44mm', None]), 'okb')
    body = f'<div class="wrap" style="grid-template-columns: 1.05fr 1fr 1.05fr"><div class="col">{c1}</div><div class="col">{c2}</div><div class="col">{c3}</div></div>'
    return a3page('18-1_共同作業_仕組みと機能仕様_開発者', '18-1 共同作業（同時編集）仕組みと機能仕様', '権限の違う複数の利用者が同じレポートを同時に入力したとき：仕組み・守っている決まり・ロックの有無・権限との関係',
                  'DV-CO1', body, '詳細：DEV-06 共同作業 仕組みと機能仕様（A4）／確認：ソース読解＋BackEnd の保存処理を実行（12 通り）＋デモ画面を 3 ブラウザで操作（9 通り）', EX)

# ================================================================ 18-2
CODE = '''// rules.ts 80：1 段目（読んだ時の版 ＝ DB の版か）
if (!stored) return 0;                       // 新規は照合しない
if (sent == null || sent === '') throw 409 'version が必要です';
if (Number(sent) !== stored.version) throw 409 '他の端末で更新されています';
return stored.version + 1;
// api.ts 36・145：2 段目（置き換える瞬間に版が同じ文書だけ）
replaceOne({ _id: id, version: 読んだ版 }, 文書)
if (matchedCount === 0) throw 409 '他の端末で更新されています';'''

def p2():
    flow = tblc(['#', '処理', '内容', '断ると'], [
        ['1', '認証', 'トークン検証。役割はサーバーの最新定義', '401'],
        ['2', '必須・患者', 'patientRef・header・id／患者の存在', '400'],
        ['3', '保存済みを読む', 'findOne(_id) → oldDoc（無ければ新規）', '—'],
        ['4', '編集の権限', "requirePermission('edit')", '403'],
        ['5', '<b>1 段目</b>', 'checkVersion：送られた版 ＝ oldDoc の版', '<b>409</b>'],
        ['6', '確定・照合の権限', 'status 変更 → confirm／verified 変更 → verify', '403'],
        ['7', '確定ロック', '確定のまま内容（比べない項目以外）が違う', '409'],
        ['8', '登録履歴', '既存行の変更・削除', '409'],
        ['9', '記録者の付与', 'stampHistory：追加行の by ＝ ログイン者', '—'],
        ['10', '<b>2 段目</b>', 'replaceOne(_id＋読んだ版)／新規は insertOne。version＋1', '<b>409</b>'],
        ['11', '監査ログ', 'UPDATE_REPORT＋変わった項目（auditDiff）', '—'],
        ['12', '応答', '保存した文書（新しい version）', '200']], w=['6mm', '22mm', None, '11mm'])
    c1 = box('① PUT /reports/:id の処理の順番', flow + '<p class="muted">権限 → 楽観ロック → 業務ルールの順（api.ts 137 のコメント）。患者 PUT は 権限 → 患者 ID 重複 → 版 → 置換。</p>') + \
        box('② 衝突の検出は 2 段構え', f'<pre>{esc(CODE)}</pre>' + tblc(['段', '防ぐもの'], [
            ['1 段目', '開いてから保存するまでの間の他人の保存（ほとんど）'],
            ['2 段目', 'サーバーが読んで書くまでの一瞬の割り込み（MongoDB の 1 文書の原子的な置換）']], w=['14mm', None])) + \
        box('②-2 version の流れ', tblc(['場面', 'version'], [
            ['GET（一覧・1 件）', '必ず付けて返す（無い古い文書は 0）'],
            ['新規の保存', '照合せず 0 で insertOne'],
            ['既存の保存', '送られた版 ＝ DB の版なら ＋1 で置換。応答で新しい版を返し、画面は draft を作り直す'],
            ['版 0 の置換条件', 'version が 0 または存在しない'],
            ['監査ログ', 'version・updatedAt・history は差分に含めない']], w=['30mm', None]))
    merge = '''<div class="mg"><div>DB：version 0<br>疾病 AMI／治療方針 内服</div><div>秘書：疾病 → AMI（下壁）<br>PUT version 0</div><div>医師：治療方針 → 再評価<br>PUT version 0</div>
<div class="g">200 → version 1<br>文書を丸ごと置換</div><div class="g">秘書の変更が入る</div><div class="r"><b>409</b>（別の項目でも）<br>医師の変更は入らない</div></div>
<p style="margin-top:1mm">項目ごとの比較（auditDiff）は成功した保存の監査ログ用だけ。医師は開き直して入れ直す → version 2 で両方残る。</p>'''
    c2 = box('③ 同時保存（2 段目で検出）', f'<div class="dg">{dg.seq_s2()}</div>') + \
        box('④ 変更データのマージ：行わない', merge) + \
        box('⑤ 衝突したときの対応', tblc(['項目', '動き'], [
            ['応答', '409 と {"error": "…"}。画面はそのまま赤いトーストに'],
            ['DB', '変えない（置換前に断る／条件で 0 件）'],
            ['監査ログ', '残さない（断った保存の記録は無い）'],
            ['再試行', 'サーバーも画面も自動ではしない'],
            ['応答の情報', 'メッセージだけ（最新の版・更新者・違う項目は返さない）']], w=['18mm', None]))
    c3 = box('⑥ ロック', tblc(['種類', '有無', '実装'], [
        ['編集ロック', NO, 'GET で何も記録しない（VIEW_REPORT の監査のみ）'],
        ['楽観ロック', OK, 'version 2 段'], ['確定ロック', OK, 'rules.ts 61：status＝確定 のまま内容変更 → 409。削除も 409'],
        ['登録履歴', OK, '既存行は変更・削除不可（追加のみ）'], ['DB ロック・トランザクション', NO, '1 文書の原子的置換のみ']], w=['28mm', '8mm', None])) + \
        box('⑦ 権限との組み合わせ（実行結果）', tblc(['場面', '結果'], [
            ['閲覧者が保存', '403（版より先に判定）'], ['医師が確定 → 秘書が古い版で保存', '409 他の端末で更新'],
            ['秘書が開き直して内容変更', '409 確定済み'], ['秘書が確定解除（API 直接）', '403 確定・確定解除'],
            ['秘書が確定中に登録者だけ変更', '200'], ['医師が確定中に削除', '409']], w=[None, '42mm'])) + \
        box('⑧ データごとの注意（実行で確認）', tblc(['場面', '結果'], [
            ['削除 → 開いていた人が保存', '<b>新規として復活</b>（version 0）。登録履歴 8 行の記録者が<b>全部</b>保存者に'],
            ['患者 200・レポート 409 → 再保存', '<b>自分と</b>患者で 409（画面の患者の版が古い）'],
            ['同じ患者 ID を同時に新規登録', '片方 <b>500</b>（一意索引の重複。順番なら 409）'],
            ['マスタを 2 人が保存', '<b>後勝ち</b>（version なし・知らせなし）'],
            ['選択値マスタを 2 人が保存', '後の人 409。変更前を option_category_history に']], w=['40mm', None]), 'warn') + \
        box('⑨ 改善案（BackEnd）', '<ul>' + ''.join(f'<li>{x}</li>' for x in [
            '項目単位の保存（PATCH・元の値つき）で別項目は衝突させない', '409 に最新の版・更新者・時刻を付ける',
            '削除に If-Match と論理削除。PUT の新規は「存在しない」とき限定', '患者＋レポートをトランザクションで一括保存',
            '重複エラー（11000）を 409 に／マスタにも version', '編集中の記録（TTL つきソフトロック）・409 も監査ログへ']) + '</ul>', 'okb')
    body = f'<div class="wrap" style="grid-template-columns: 1fr 1fr 1fr"><div class="col">{c1}</div><div class="col">{c2}</div><div class="col">{c3}</div></div>'
    return a3page('18-2_共同作業_BackEnd同時書き込み_開発者', '18-2 共同作業（同時編集）BackEnd の同時書き込み処理', '保存 API の処理順・衝突の検出（2 段構え）・マージの有無・衝突時の対応・ロック・権限との組み合わせ',
                  'DV-CO2', body, '詳細：DEV-07 BackEnd の同時書き込み処理（A4）／backend-node/src の rules.ts・routes/api.ts を変更せずに動かし、MongoDB をメモリ上の DB に替えて確認（2026-12-07）', EX)

# ================================================================ 18-3
def fr(n, cap, num):
    return f'<figure>{img(n)}<figcaption><span class="n">{num}</span>{cap}</figcaption></figure>'

def p3():
    sb = '<div class="sb fx">' + ''.join([
        fr('f01_open.png', '秘書と医師が同じレポートを開く。<b>誰が開いているかは出ない</b>', 1),
        fr('f02_dirty.png', '秘書が「疾病」を変更 → 保存ボタンが赤い「保存 ●」', 2),
        fr('f03_saved.png', '秘書が保存：緑「保存しました」（2.2 秒）。version 0 → 1', 3),
        fr('f04_conflict.png', '医師が「治療方針」を変えて保存：<b>赤「他の端末で更新されています。再読み込みしてください」</b>（5 秒）。入力は残り「保存 ●」のまま', 4),
        fr('f05_navconfirm.png', '最新を読むには開き直す → 移動の確認「変更が有ります…」（取消／キャンセル）', 5),
        fr('f06_yellow.png', '「キャンセル」：留まって変更欄が黄色（入れ直す項目の確認に使える）', 6),
        fr('f07_reloaded.png', '「取消」→ 開き直し：秘書の変更が見え、<b>医師の入力は消えている</b>', 7),
        fr('f08w.png', '入れ直して保存 → 成功。登録履歴に 2 人の保存が並ぶ', 8)]) + '</div>'
    top = box('① 同じレポートを 2 人が編集したときの画面（Remote DB・実際の画面）', sb)
    lock = '<div class="sb fl" style="grid-template-columns: 1fr 1fr">' + ''.join([
        fr('f10_conflict.png', '医師が確定・保存の後、秘書が古い画面で保存：<b>409「他の端末で更新」</b>（「確定済み」とは出ない）', 9),
        fr('f11_stale.png', '秘書の一覧：実際は確定なのに<b>「入力中」のまま</b>（自動更新なし）', 10),
        fr('f12_locked.png', '秘書が開き直す：ロックの帯・全項目読取専用。確定ボタンは押せない（権限なし）', 11),
        fr('f14_view.png', '閲覧者：「閲覧のみの権限のため編集できません」。保存は押せない', 12)]) + '</div>'
    st = box('② 画面の状態（1 端末から見た動き）', f'<div class="dg dgh">{dg.fe_state()}</div>')
    attn = box('④ 注意が必要な動き', '<div class="sb" style="grid-template-columns: 1fr 1fr">' + ''.join([
        fr('f15_p1.png', '患者とレポートを変更：1 回目は患者 200・レポート 409', 13),
        fr('f16_p2.png', '2 回目：<b>自分の保存と</b>患者で 409（画面の患者の版が古い）', 14),
        fr('f18_double.png', '保存の連打：2 回目は 409 だが「保存しました」で上書きされ見えない', 15),
        fr('f17_local.png', 'Local Storage 版の 2 タブ：両方成功し、先のタブの変更が<b>黙って消える</b>', 16)]) + '</div>' +
        '<ul style="margin-top:1mm"><li>削除されたレポートを開いていた人の画面は変わらず、保存すると<b>復活</b>する（トーストは「保存しました」）。</li>'
        '<li>選択値マスタの 409 は、F5 か一覧の取り直しまで続く。マスタは後勝ちで何も出ない。</li>'
        '<li>401（ログイン切れ）は draft を残してログイン画面へ。再ログイン後の保存は、その間の他人の保存と 409 になりうる。</li></ul>', 'warn')
    ev = box('⑤ きっかけと画面', tblc(['きっかけ', '自分の画面', 'draft', '一覧'], [
        ['他人の保存・確定・削除', '変わらない', '変わらない', '変わらない'],
        ['自分の保存 200', '緑・保存ボタン通常', '返却値で作り直す', '全件取り直す'],
        ['自分の保存 409／403', '赤 5 秒・保存 ●', '変わらない', '変わらない'],
        ['移動 → キャンセル', '留まる・黄色', '変わらない', '—'],
        ['移動 → 取消', '移動', '入力を捨てる', '—'],
        ['開き直す', '最新（確定なら帯）', 'GET で作り直す', '変わらない']], w=['32mm', None, '28mm', '22mm']))
    imp = box('⑥ 改善案（FrontEnd）', '<ul>' + ''.join(f'<li>{x}</li>' for x in [
        '409 をダイアログに：「〇〇さんが保存しました」＋［最新を読み自分の変更を重ねる］［捨てて読む］',
        '三方向マージ（開いた時・自分・最新）で、同じ項目だけ選ばせる', '編集中の人の表示・version の定期確認と「更新あり」の帯',
        '保存中はボタン無効／患者の版を成功時に更新／一覧に「最新にする」']) + '</ul>', 'okb')
    body = f'''<div class="wrap" style="grid-template-rows: auto 1fr; grid-template-columns: 1fr">{top}
<div class="wrap" style="grid-template-columns: 1fr 1fr 1fr">
<div class="col">{box('③ 確定・権限と同時編集', lock)}</div><div class="col">{st}{ev}</div><div class="col">{attn}{imp}</div></div></div>'''
    return a3page('18-3_共同作業_FrontEnd画面の動き_開発者', '18-3 共同作業（同時編集）FrontEnd の画面の動き', '秘書（鈴木 花子）・医師（山田 太郎）・閲覧者が同じレポートを同時に開いて入力・保存したときの画面',
                  'DV-CO3', body, '詳細：DEV-08 FrontEnd の画面の動き（A4）／デモ HTML を Remote DB（backend-node の保存処理）につなぎ、3 つのブラウザで操作して撮影（1600×900、2026-12-07）。赤枠は説明用に追記', EX)

for f in sys.argv[1:] or ['1', '2', '3']:
    print({'1': p1, '2': p2, '3': p3}[f]())
