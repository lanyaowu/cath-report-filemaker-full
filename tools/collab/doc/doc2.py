"""DEV-07 共同作業（同時編集）BackEnd の同時書き込み処理 詳細説明書（A4 縦）"""
from dc import *
import dg, facts

TT = '<span class="tag t-ok">○</span>'
NG = '<span class="tag t-ng">×</span>'
WA = '<span class="tag t-wa">△</span>'

def flowtbl(rows):
    return table(['#', '処理', '内容', '断るとき'], rows, cls=['c', 'nw', '', ''], widths=['7mm', '34mm', None, '52mm'])

CODE_VER = '''// rules.ts 80〜88：楽観ロック（保存済みの version と送られた version を照合）
export function checkVersion(kind, stored, sent): number {
  if (!stored) return 0;                               // 保存済みが無い → 新規（照合しない）
  const current = Number(stored.version ?? 0);         // version が無い古い文書は 0
  if (sent === undefined || sent === null || sent === '')
    throw new RuleError(409, `version が必要です（この${kind}を再読み込みしてから保存してください）`);
  if (Number(sent) !== current)
    throw new RuleError(409, `この${kind}は他の端末で更新されています。再読み込みしてください`);
  return current + 1;                                  // 保存する文書の新しい version
}

// routes/api.ts 36〜37：置き換えの条件（読んだ時の version のままの文書だけ）
const versionFilter = (id, v) =>
  v === 0 ? { _id: id, $or: [{ version: 0 }, { version: { $exists: false } }] }
          : { _id: id, version: v };

// routes/api.ts 144〜146：条件付きの置き換え（一致 0 件 ＝ 間に誰かが保存した）
const r = await coll(COLL.reports).replaceOne(versionFilter(id, Number(oldDoc.version ?? 0)), toDoc(body));
if (r.matchedCount === 0) throw new RuleError(409, 'このレポートは他の端末で更新されています。再読み込みしてください');'''

CODE_LOCK = '''// rules.ts 19〜20：確定中でも比べない項目
const IGNORE_TOP = new Set(['id', '_id', 'status', 'verified', 'history', 'version', 'createdAt', 'updatedAt']);
const IGNORE_HEADER = new Set(['registrant']);
// rules.ts 61〜63：確定のまま保存するとき、比べない項目以外が 1 つでも違えば 409
if (oldStatus === '確定' && newStatus === '確定' && !jsonEqual(lockedContent(old), lockedContent(neu)))
  throw new RuleError(409, '確定済みのため編集できません（ステータスを「入力中」に戻してください）');
// rules.ts 64〜68：登録履歴は既存の行の変更・削除を禁止（追加のみ）
if (newH.length < oldH.length || !oldH.every((h, i) => jsonEqual(h, newH[i])))
  throw new RuleError(409, '登録履歴は変更・削除できません（追加のみ）');'''

CODE_STAMP = '''// rules.ts 72〜77：今回追加された履歴の記録者をログイン中の利用者にする
export function stampHistory(u, oldLength, neu, now) {
  const h = Array.isArray(neu.history) ? [...neu.history] : [];
  if (h.length <= oldLength) h.push({ at: now, by: u.displayName, action: oldLength === 0 ? '新規作成' : '保存' });
  for (let i = oldLength; i < h.length; i++) h[i] = { ...h[i], by: u.displayName };   // ← oldLength=0 なら全行
  neu.history = h;
}'''

body = f'''
<h1 id="s0" class="nobreak" style="break-before:page">0　この文書について</h1>
<p>複数の利用者が同じデータを同時に保存したときに、BackEnd（backend-node：Node.js・Express・MongoDB）が何をするかを説明します。
3 冊の 2 冊目です（1：仕組みと機能仕様、3：FrontEnd の画面の動き）。</p>
<div class="key">
<div><b>検出：2 段構え</b>① 読んだ文書の version と送られた version を比べる。② 置き換えを「_id と version が一致する文書だけ」にする。</div>
<div><b>マージ：しない</b>文書を丸ごと置き換える。項目ごとの比較は監査ログの記録にだけ使う。</div>
<div><b>衝突したら：409</b>DB は変えず、監査ログにも残さない。再試行もしない。画面に読み直しを求める。</div>
<div><b>ロック：版と確定だけ</b>編集中のロックは無い。確定ロックは status で判断し、誰が開いているかとは無関係。</div>
<div><b>権限：先に判定</b>認証 → 権限（編集）→ version → 確定・照合の権限 → 確定ロック → 登録履歴 の順。</div>
<div><b>例外あり</b>マスタは後勝ち、削除は版を見ない、患者とレポートは別々に保存、同時の新規患者は 500。</div>
</div>
<p>記載はソースを読んだうえで、保存の処理（rules.ts・routes/api.ts・security.ts）を手を加えずに動かして確かめました（MongoDB の代わりにメモリ上の DB を使用。7 章）。</p>

<h1 id="s1">1　保存の API と処理の順番</h1>
<h2 id="s1-1">1.1　対象の API</h2>
{table(['API', '権限', '同時更新の検知', 'ソース（routes/api.ts）'], [
    ['PUT・POST /reports/:id', 'edit（＋confirm・verify）', f'{TT} version 2 段', '129〜154 upsertReport'],
    ['PUT・POST /patients/:id', 'edit', f'{TT} version 2 段＋患者 ID の重複', '66〜84 upsertPatient'],
    ['PUT /options/:code', 'masters（管理者）', f'{TT} version 2 段', '233〜253'],
    ['PUT /masters', 'masters（管理者）', f'{NG} なし（後勝ち）', '198〜207'],
    ['DELETE /reports/:id', 'deleteReport', f'{WA} 確定済みのみ 409', '174〜184'],
    ['DELETE /patients/:id', 'deletePatient', f'{WA} レポートがあれば 409', '88〜98'],
], cls=['nw', '', '', 'nw'])}
<p>すべての API は {C('/api')} の下で、{C('authenticate')}（トークンの確認。役割は利用者定義の最新のもの）を通ってから呼ばれます。業務ルールの違反は {C('RuleError')} として投げ、{C('wrap')} が {C('{{"error": "…"}}')} の形で返します。それ以外の例外は共通のエラー処理で 500 になります。</p>

<h2 id="s1-2">1.2　レポートの保存（PUT /reports/:id）</h2>
{flowtbl([
    ['1', '認証', 'Authorization: Bearer のトークンを検証し、req.user を設定（auth.ts authenticate）', '401 ログインが必要です'],
    ['2', '必須の確認', 'patientRef・header があるか、id があるか（requireBody・requireId）', '400 必須項目がありません／id が必要です'],
    ['3', '患者の存在', 'patients から patientRef の患者を読む', '400 患者が存在しません'],
    ['4', '保存済みを読む', 'cath_reports から同じ _id の文書を読む（oldDoc）。無ければ新規', '—'],
    ['5', '編集の権限', "requirePermission(user, 'edit')", '403（編集）'],
    ['6', '<b>version の照合</b>', 'checkVersion：送られた version と oldDoc.version（無ければ 0）を比べる。新規は照合しない。新しい version ＝ 現在 ＋1', '<b>409</b> 他の端末で更新／version が必要'],
    ['7', '確定・照合の権限', 'status が変われば confirm、verified が変われば verify の権限', '403（確定・確定解除／照合）'],
    ['8', '確定ロック', '確定のまま保存するとき、比べない項目以外が同じか（lockedContent・jsonEqual）', '409 確定済みのため編集できません'],
    ['9', '登録履歴の検査', '既存の行が変わっていないか・減っていないか', '409 登録履歴は変更・削除できません'],
    ['10', '登録履歴の記録者', 'stampHistory：今回追加された行の by をログイン中の利用者に。追加が無ければ 1 行足す', '—'],
    ['11', '<b>条件付きの置き換え</b>', '既存：replaceOne({{_id, version: 読んだ版}}, 文書)。新規：insertOne。version・updatedAt・createdAt を付ける', '<b>409</b>（一致 0 件のとき）'],
    ['12', '監査ログ', "UPDATE_REPORT／CREATE_REPORT。status・verified の変化を detail に、変わった項目を changes に（auditDiff）", '—（失敗しても保存は成功）'],
    ['13', '応答', '保存した文書（新しい version つき）を 200 で返す', '—'],
])}
<div class="note"><b>順番の意味</b>　コメント（api.ts 137 行）にあるとおり、権限 → 楽観ロック → 業務ルールの順で、「他の端末の更新を先に知らせる」設計です。このため、他の人が確定した直後の古い版での保存は「確定済み」ではなく「他の端末で更新されています」になります（7 章 S4）。</div>

<h2 id="s1-3">1.3　患者の保存（PUT /patients/:id）</h2>
{flowtbl([
    ['1', '編集の権限', "requirePermission(user, 'edit')", '403（編集）'],
    ['2', '必須の確認', 'patientId・name・id', '400'],
    ['3', '患者 ID の重複', '同じ patientId で _id が違う患者があるか（findOne）', '409 患者ID … は既に登録されています'],
    ['4', 'version の照合', 'checkVersion（新規は照合しない）', '409 この患者は他の端末で更新されています'],
    ['5', '置き換え／登録', '既存は replaceOne（versionFilter）、新規は insertOne。patientId は一意索引（db.ts 38）', '409（一致 0 件）／<b>500（同時の新規で索引の重複）</b>'],
    ['6', '監査ログ', 'UPDATE_PATIENT／CREATE_PATIENT（変わった項目つき）', '—'],
])}

<h1 id="s2">2　衝突の検出（2 段構え）</h1>
<h2 id="s2-1">2.1　仕組み</h2>
<p>サーバーは保存のたびに「読む（findOne）→ 確かめる → 書く（replaceOne）」の順で処理します。Node.js は 1 つのプロセスで非同期に動くため、DB の読み書きを待つ間に別の利用者の保存が割り込むことがあります。そこで 2 か所で確かめます。</p>
{table(['段', '場所', '比べるもの', '防げること'], [
    ['1 段目', 'checkVersion（rules.ts 80）', '画面が読んだ時の version と、いま DB にある version', '画面を開いてから保存するまでの間に、他の人が保存した場合（ほとんどの衝突はここ）'],
    ['2 段目', 'replaceOne の条件（api.ts 36・145）', '置き換える瞬間の DB の version と、手順 4 で読んだ version', 'サーバーが読んでから書くまでの短い間に、別の保存が割り込んだ場合'],
], widths=['14mm', '46mm', None, '62mm'])}
<p>MongoDB の replaceOne は 1 つの文書について、条件の確認と置き換えを分けずに行います。2 段目の条件で一致しなければ何も書かず、{C('matchedCount = 0')} が返ります。</p>
<pre>{esc(CODE_VER)}</pre>
{fig(dg.seq_s2(), '図 1　同じ version の保存が重なった場合（1 段目を両方が通り、2 段目で片方を止める。7 章 S2 で確認）', '150mm')}

<h2 id="s2-2">2.2　version の流れ</h2>
{table(['場面', 'version'], [
    ['GET（一覧・1 件）', 'withVersion で必ず付けて返す。DB に無い（保存前のサンプル等）なら 0'],
    ['新規の保存', 'checkVersion は 0 を返し、version 0 で insertOne'],
    ['既存の保存', '送られた version ＝ DB の version なら、DB の version ＋1 で置き換え'],
    ['version 0 の置き換え', '条件は「version が 0」または「version が無い」（古い文書に対応）'],
    ['監査ログ', 'version・updatedAt・createdAt・history は差分に含めない（auditDiff.ts 19）'],
], widths=['36mm', None])}

<h1 id="s3">3　変更データのマージ</h1>
<h2 id="s3-1">3.1　マージは行わない</h2>
<ul>
<li>保存は文書全体の置き換え（replaceOne）。画面は 9 セクションを含むレポート全体を送る。</li>
<li>サーバーは「どの項目が変わったか」で衝突を判断しない。version が違えば、別のセクションの変更でも 409 にする。</li>
<li>項目ごとの比較（auditDiff）は、成功した保存の監査ログ（changes：パス・変更前・変更後）を作るためだけに使う。</li>
<li>画面側にもマージの処理は無い。409 のあとは、利用者が開き直して（自分の入力を捨てて）入れ直す。</li>
</ul>
<div class="cols">
<div class="warn"><b>マージしないことで防げること</b><br>2 人の入力が混ざり、どちらも意図しない組み合わせ（例：病変の数と病変ごとの値が食い違う）になることを防ぐ。後の人は必ず最新の内容を見てから保存する。</div>
<div class="note"><b>代わりに起きること</b><br>別々の画面を分担していても衝突する。後の人の入力は捨てられる（画面に残るが、保存するには入れ直しが必要）。</div>
</div>
<h2 id="s3-2">3.2　確かめた例（7 章 S1）</h2>
{table(['順', '操作', '結果'], [
    ['1', '秘書・医師が rp-1（version 0）を開く', '—'],
    ['2', '秘書が cathRecord（疾病）を変えて保存', '200・version 1'],
    ['3', '医師が pci（治療方針）を変えて保存（version 0 のまま）', '<b>409</b>（別の項目だが断る）'],
    ['4', '医師が開き直し（version 1）、治療方針を入れ直して保存', '200・version 2。cathRecord＝秘書の入力、pci＝医師の入力'],
    ['5', '登録履歴', '新規作成／鈴木 花子 → 保存／鈴木 花子 → 保存／山田 太郎'],
], cls=['c', '', ''], widths=['8mm', None, '70mm'])}

<h1 id="s4">4　衝突したときの対応</h1>
{table(['項目', '動き'], [
    ['応答', '409 と {"error": "…"}。メッセージは画面がそのままトーストに出す（RemoteStorageAdapter：400・403・409・429 は業務上のメッセージとして表示）'],
    ['DB', '何も変えない（置き換え前に断る、または条件で一致しない）'],
    ['監査ログ', '記録しない（audit は置き換えの成功後に呼ぶ）。409 で断ったことは残らない'],
    ['再試行', 'サーバーはしない。画面も自動ではしない'],
    ['応答に含む情報', 'メッセージのみ。いまの version・更新した人・更新日時・違う項目は返さない'],
    ['患者とレポート', '別々の API・別々の置き換え（トランザクションなし）。画面は患者 → レポートの順に送るため、レポートだけ 409 になると患者は保存済みのまま残る'],
], widths=['30mm', None])}
<div class="note"><b>どの変更が残ったかを後で調べるには</b>　監査ログ（GET /audit、管理者）と項目ごとの変更履歴（GET /reports/:id/history）に、成功した保存ごとの利用者・日時・変わった項目が残ります。409 で断られた保存は記録されないため、「誰が保存しようとして断られたか」は分かりません。</div>

<h1 id="s5">5　ロック</h1>
<h2 id="s5-1">5.1　ロックの有無</h2>
{table(['種類', '有無', 'サーバーでの実装'], [
    ['編集ロック（悲観ロック）', f'{NG} 無し', '開く（GET）ときに何も記録しない。「誰が編集中か」の情報も無い。GET /reports/:id は監査ログに VIEW_REPORT を残すだけ'],
    ['楽観ロック', f'{TT} 有り', 'version の照合（2 章）'],
    ['確定ロック', f'{TT} 有り', 'status＝確定 のまま内容を変える保存を 409 で断る（rules.ts 61）。確定済みの削除も 409（api.ts 179）'],
    ['登録履歴の保護', f'{TT} 有り', '既存の行の変更・削除を 409 で断る（rules.ts 66）'],
    ['DB のロック・トランザクション', f'{NG} 使わない', 'MongoDB の 1 文書の原子的な置き換えだけを使う'],
    ['ログイン失敗のロック', f'{TT} 有り（別物）', '5 回失敗で 15 分（security.ts LoginThrottle）。サーバーのメモリに持つため再起動で消える'],
], widths=['40mm', '22mm', None])}
<h2 id="s5-2">5.2　確定ロックの中身</h2>
<pre>{esc(CODE_LOCK)}</pre>
<ul>
<li>確定中でも変えられるのは status・verified・header.registrant（登録者）・history（追加のみ）。version・updatedAt などサーバーが付ける項目も比べない。</li>
<li>確定と同時に内容を変える（入力中 → 確定 で保存）ことはできる。確定解除と同時に内容を変える（確定 → 入力中）こともできる（confirm の権限が必要）。</li>
<li>確定ロックは「status が確定か」だけで決まり、確定した人や開いている人とは関係しない。</li>
</ul>

<h1 id="s6">6　権限と同時書き込み</h1>
<h2 id="s6-1">6.1　判定の順番と結果</h2>
{table(['場面', '結果', '理由'], [
    ['閲覧者が保存（古い version でも）', '403（編集）', '権限（手順 5）が version（手順 6）より先'],
    ['秘書が保存。その前に医師が確定済み', '409 他の端末で更新', 'version が先。確定かどうかはまだ見ない'],
    ['秘書が開き直して内容を変えて保存', '409 確定済み', '確定ロック'],
    ['秘書が確定を解除して保存（API を直接）', '403（確定・確定解除）', 'confirm の権限が無い'],
    ['秘書が確定中に登録者だけ変えて保存', '200', '登録者は確定中も変えられる（edit の権限で可）'],
    ['医師が確定中に照合して保存', '200', 'verified は確定中も変えられる（verify の権限）'],
    ['医師が確定中のレポートを削除', '409', '確定済みは削除できない'],
    ['削除されたレポートを秘書が保存（照合済み）', '403（照合）', '新規扱いのため verified の変化（false → true）とみなされる'],
], widths=['66mm', '36mm', None])}
<h2 id="s6-2">6.2　役割</h2>
{table(['権限', '管理者', '医師', '秘書', '閲覧'], [
    ['read（閲覧）', '○', '○', '○', '○'], ['edit（編集・保存）', '○', '○', '○', '－'], ['confirm（確定・確定解除）', '○', '○', '－', '－'],
    ['verify（照合）', '○', '○', '－', '－'], ['deleteReport', '○', '○', '－', '－'], ['deletePatient', '○', '－', '－', '－'],
    ['masters（マスタ・選択値）', '○', '－', '－', '－'],
], cls=['', 'c', 'c', 'c', 'c'], widths=[None, '20mm', '20mm', '20mm', '20mm'])}
{fig(dg.seq_lock(), '図 2　確定と編集が重なった場合（7 章 S4）', '140mm')}

<h1 id="s7x">7　データごとの注意点</h1>
<h2 id="s7x-1">7.1　削除と保存が重なる</h2>
<p>削除（DELETE /reports/:id）は version を見ません。削除のあとに、そのレポートを開いていた人が保存すると、保存済みが無いため新規作成として登録されます。</p>
{fig(dg.seq_del(), '図 3　削除後の保存で、レポートが戻る（7 章 S5 で確認）', '140mm')}
<pre>{esc(CODE_STAMP)}</pre>
<ul>
<li>新規扱いのため stampHistory の oldLength は 0 になり、送られた登録履歴の<b>すべての行の記録者</b>が保存した人に書き換わる（確認：8 行すべてが「佐藤 健一」）。</li>
<li>監査ログは DELETE_REPORT のあとに CREATE_REPORT が残る。</li>
<li>照合済みのレポートでは、新規扱いで verified の変化とみなされ、秘書の保存は 403（照合）になる。</li>
</ul>
<h2 id="s7x-2">7.2　患者とレポートを別々に保存</h2>
<ul>
<li>同じ患者の別のレポートを 2 人が開き、両方が患者の項目を変えると、後の人は患者で 409 になり、レポートも保存されない（画面は患者を先に送るため）。</li>
<li>患者の保存に成功し、レポートだけ 409 になった場合、患者の version は ＋1 されているが、画面は古い version のまま持っている。もう一度保存すると、<b>自分の保存と</b>患者で 409 になる（S7）。開き直すまで保存できない。</li>
</ul>
<h2 id="s7x-3">7.3　新規の患者を同時に登録</h2>
<p>患者 ID の重複は findOne で先に確かめますが、確かめてから登録するまでの間に別の登録が入ると、一意索引（patients.patientId）の重複エラーになります。このエラーは RuleError ではないため、共通のエラー処理で 500「サーバーでエラーが発生しました」になります（S8）。</p>
<h2 id="s7x-4">7.4　マスタ（医師・施設・デバイス）</h2>
<p>PUT /masters は version を持たず、{C("replaceOne({_id:'default'}, …, {upsert:true})")} で置き換えます。2 人の管理者が同時に編集すると、後に保存した内容だけが残り、先の変更は知らせなく消えます（S9）。監査ログも UPDATE_MASTERS だけで、変わった項目は残りません。</p>
<h2 id="s7x-5">7.5　選択値マスタ</h2>
<p>レポートと同じ 2 段の検出に加えて、置き換える前の内容を option_category_history に 1 件残します（updateOne の条件：{C('{_id, version}')}、version 0 は {C('$in: [0, null]')}）。保存済みのコードの削除は checkOptionItems が断ります（使用停止で運用）。</p>

<h1 id="s8">8　確かめた結果</h1>
<p>backend-node/src の rules.ts・routes/api.ts・security.ts・auditDiff.ts・options.ts を変更せずに読み込み、db.ts（MongoDB）と auth.ts（監査ログ）だけをメモリ上の代わりに差し替えて実行しました（Node.js 22）。同時の場面は、2 つの保存を同時に呼び出して再現しています。</p>
{table(['#', '操作', '結果'], [[a, b, c] for a, b, c in facts.BE], cls=['c', '', ''], widths=['10mm', '60mm', None])}
<div class="note"><b>補足</b>　S2 では、2 段目（replaceOne の条件）で検出したことを、検出箇所に印を付けて確かめました。S8 の 500 は、一意索引を同じ規則で再現したものです。</div>

<h1 id="s9">9　改善案（BackEnd）</h1>
{table(['#', '案', '内容', '規模'], [
    ['1', '項目単位の保存（PATCH）', '画面は変えた項目のパス・元の値・新しい値だけを送る。サーバーは「元の値のままの項目だけ置き換える（$set）」。別の項目なら衝突しない。同じ項目なら 409 と衝突した項目の一覧を返す', 'L'],
    ['2', '409 に情報を付ける', '最新の version・updatedAt・最後に保存した人（history の最後）を返す。画面での説明と「読み直して重ねる」に使う', 'S'],
    ['3', '削除の version と論理削除', 'DELETE にも version（If-Match）を求める。削除は deleted フラグにし、削除済みへの保存は 409／410。PUT で新規を作るのは「存在しない」ときだけ', 'S'],
    ['4', '患者とレポートの一括保存', 'MongoDB のトランザクション（セッション）で両方を保存し、どちらかが 409 なら両方戻す', 'M'],
    ['5', '重複エラーを 409 に', 'エラー処理で code 11000 を 409「患者ID … は既に登録されています」に変える', 'S'],
    ['6', 'マスタにも version', 'checkVersion・条件付き置換・履歴・変わった項目の監査を、選択値マスタと同じにする', 'S'],
    ['7', '編集中の記録（ソフトロック）', '「開いた人・時刻」を TTL 付きで記録する API（例：POST /reports/:id/presence）を作り、他の人に知らせる', 'M'],
    ['8', '断った保存の記録', '409 も監査ログ（例：SAVE_CONFLICT）に残し、入力が失われた場面を後で追えるようにする', 'S'],
    ['9', 'ETag／If-Match', 'version を HTTP の ETag で返し、If-Match で受け取る標準的な形にそろえる', 'S'],
], cls=['c', 'nw', '', 'c'], widths=['7mm', '38mm', None, '11mm'])}
'''

cov = cover('共同作業（同時編集）<br>BackEnd の同時書き込み処理', '詳細説明書 2／3　― 変更データのマージ・衝突の検出と対応・ロック', 'DEV-07',
            [('対象', '開発者・アプリ設計者'), ('範囲', 'backend-node/src：routes/api.ts・rules.ts・security.ts・auth.ts・db.ts'),
             ('関連', 'DEV-06 仕組みと機能仕様／DEV-08 FrontEnd の画面の動き／A3 18-2'),
             ('確認', '保存の処理をそのまま動かして 12 通り（2026-12-07）')])
print(build_a4('共同作業_2_BackEnd同時書き込み処理_詳細説明書_A4縦', '共同作業 2/3 BackEnd の同時書き込み処理', cov, body))
