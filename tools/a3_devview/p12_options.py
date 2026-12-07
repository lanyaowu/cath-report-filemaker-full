"""DV-OP 選択値マスタ（A3 横・1 枚）"""
from common import page, to_pdf, dot_svg
from fx import H, img, tbl, box, CSS

FLOW = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.34; nodesep=0.3;
 D [label=<<B>選択肢の定義</B><BR/><FONT POINT-SIZE="9">constants/options.ts の cat(…)<BR/>40 カテゴリ</FONT>>, fillcolor="#e8eaf6"];
 J [label=<<B>option-masters.json</B><BR/><FONT POINT-SIZE="9">tools/gen_option_masters.ts で作成</FONT>>, shape=note, fillcolor="#fffde7", color="#c9a400"];
 SD [label=<<B>seedOptionMasters()</B><BR/><FONT POINT-SIZE="9">起動のたび：無いカテゴリだけ追加<BR/>標準の分類は定義に合わせて上書き</FONT>>];
 DB [label=<<B>option_categories</B><BR/><FONT POINT-SIZE="9">MongoDB（_id ＝ カテゴリのコード）</FONT>>, shape=cylinder, fillcolor="#e3f2fd", color="#1565c0"];
 HI [label=<<B>option_category_history</B><BR/><FONT POINT-SIZE="9">保存前の内容（code, at↓）</FONT>>, shape=cylinder, fillcolor="#f3e5f5", color="#6a1b9a"];
 AU [label=<<B>監査ログ</B><BR/><FONT POINT-SIZE="9">UPDATE_OPTIONS</FONT>>, shape=cylinder, fillcolor="#f3e5f5", color="#6a1b9a"];
 OC [label=<<B>OptionsContext</B><BR/><FONT POINT-SIZE="9">GET /options → mergeWithDefaults</FONT>>, fillcolor="#e8f5e9", color="#2e7d32"];
 UI [label=<<B>各画面の select・radio</B><BR/><FONT POINT-SIZE="9">useOptionList → resolveOptions</FONT>>, fillcolor="#e8f5e9", color="#2e7d32"];
 ED [label=<<B>選択値マスタ画面</B><BR/><FONT POINT-SIZE="9">管理者のみ</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
 PUT [label=<<B>PUT /options/:code</B><BR/><FONT POINT-SIZE="9">masters 権限 → 版の照合 → checkOptionItems</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
 D -> J -> SD -> DB; DB -> OC -> UI; D -> OC [style=dashed, label="定義を正とする"]; ED -> PUT -> DB [label="items・version+1"]; PUT -> HI; PUT -> AU; OC -> ED [style=dotted, label="開く"];
 {{rank=same; ED; SD}}
}}''')

MODEL = tbl(['OptionCategory（1 カテゴリ）', '内容'], [
    ['<code>code</code>', '例 EXAM_ITEM（変更不可）'], ['<code>name・screen</code>', '名称・使う画面（プログラムの定義が正）'],
    ['<code>editable</code>', 'false ＝ 標準の分類（編集不可）'], ['<code>items[]</code>', '選択値（500 件まで）'],
    ['<code>version</code>', '楽観ロック（保存ごとに +1）'], ['<code>updatedAt・updatedBy</code>', '最終更新'],
], 'nw') + tbl(['OptionItem（1 選択値）', '内容'], [
    ['<code>code</code>', '<b>レポートに保存される値</b>。作成後は変更・削除しない'], ['<code>label</code>', '日本語の表示名（200 字まで）'],
    ['<code>labels</code>', '{ en, zh-CN }。空なら画面の辞書で訳す'], ['<code>sortOrder</code>', '並び順。保存時に 10, 20, 30 … に振り直す'],
    ['<code>active</code>', 'false ＝ 使用停止（新しい入力の候補から外す）'],
], 'nw')

col1 = box('① 全体の流れ', f'<div class="dg" style="height:112mm">{FLOW}</div><p class="muted">デモ・Local Storage 版はブラウザ内（<code>cath.optionMasters</code>）に保存。版の照合は Local 版でも行う</p>') + \
    box('② データモデル', MODEL)

col2 = box('③ 保存のときの検査（画面 validateCategory ＋ サーバー checkOptionItems）', tbl(['規則', 'メッセージの例'], [
    ['標準の分類は編集できない', '「〇〇」は標準の分類のため編集できません（400）'],
    ['コードは必須・50 字以内・重複なし', '3 行目：コード「IVL」が重複しています'],
    ['表示名は必須・200 字以内（en・zh-CN も 200 字）', '2 行目：表示名を入力してください'],
    ['<b>保存済みのコードは削除できない</b>', '保存済みの選択値は削除できません（使用停止にしてください）'],
    ['使用中が 1 つ以上', '使用中の選択値が 1 つもありません'],
    ['選択値は 500 件まで', '選択値は 500 件までです'],
    ['版が一致すること', 'この選択値は他の端末で更新されています。開き直してください（409）'],
])) + \
    box('④ 画面に出す選択肢（resolveOptions）', '''<ul>
<li>使用中（active）の選択値だけを sortOrder 順に出す。表示名はいまの言語（英語・中国語は labels、無ければ辞書で訳す）</li>
<li>レポートに入っている値が使用停止・マスタに無い値でも、選択肢に残して「（使用停止）」を付けて表示する（過去のレポートを壊さない）</li>
<li>マスタを取れないときは、プログラムの定義（初期値）で表示する（エラーのトースト）</li></ul>''') + \
    box('⑤ 読み込み時の合成（mergeWithDefaults）', '''<ul>
<li>保存済みが無いカテゴリ（新しく追加した選択肢）は初期値を使う</li>
<li><b>標準の分類（editable=false）は常にプログラムの定義</b>を使う（自動判定・レジストリで値を使うため）</li>
<li>名称・画面・編集可否は定義が正。選択値（items）は保存済みを使う</li></ul>''') + \
    box('⑥ 変更の記録', '''<ul>
<li><code>option_category_history</code> に保存前の items 全体（code・at・by・version）</li>
<li>監査ログ UPDATE_OPTIONS：detail は要約（例「追加:IVL 使用停止:Filtrap 表示名:Ryurei→Ryurei NC 並べ替え」）、changes は選択値ごとの表示名・使用・並び順（パス「コード.項目」）</li></ul>''')

col3 = box('⑦ 選択値マスタ画面（トップバー「選択値」・管理者のみ）', f'''{img('m_options.png')}
<ul><li>左でカテゴリを選ぶ（名称・選択値で検索）。🔒 は標準の分類（表示のみ）</li>
<li>右で順序（▲▼）・コード・表示名・英語・中国語・使用を編集。「＋ 追加」で行を足す（コードが空なら表示名をコードにする）</li>
<li>保存はカテゴリ単位。保存済みの行のコードは変更できず、削除の代わりに「使用」を外す</li>
<li>未保存のまま別のカテゴリ・閉じるときは「破棄して移動／閉じる」の確認</li></ul>''') + \
    box('⑧ 数と役割', tbl(['', ''], [['カテゴリ', '40（編集可 26・標準の分類 14）'], ['選択値', '243（初期値）'], ['編集', '管理者（masters 権限）'], ['読み込み', '全員（ログイン中）']], 'nw')) + \
    box('⑨ 注意と限界', '''<ul>
<li>検査報告書は保存値（コード）のまま印刷し、表示名・言語に置き換えない</li>
<li>履歴（option_category_history）を見る・戻す画面は無い</li>
<li>デモの「サンプルデータを投入」は選択値マスタを初期値に戻さない</li>
<li>マスタ管理外の選択肢（− ＋ 不明 など汎用のもの）はプログラムの定義のまま</li></ul>''', 'warn')

body = f'<div class="wrap" style="grid-template-columns:130mm 136mm 1fr"><div class="col">{col1}</div><div class="col">{col2}</div><div class="col">{col3}</div></div>'
html = page('選択値マスタ（画面の選択肢の管理）', 'コードで保存し、表示名・並び・使用停止で運用する。流れ・データ・保存の検査・表示の規則・画面・記録を 1 枚で',
            'DV-OP', body, 'ソース：frontend/src（constants/options.ts・model/optionMaster.ts・form/OptionsContext.tsx・components/dialogs/OptionMasterDialog）、backend-node/src（options.ts・db.ts・routes/api.ts）。画面はデモ（管理者）', CSS)
print(to_pdf('12_選択値マスタ_開発者', html))
