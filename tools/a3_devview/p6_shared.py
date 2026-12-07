from common import page, to_pdf, dot_svg, F

# ================= 6a 概念図：共有のしくみ =================
CSS_A = '''
.g { height: 100%; display: grid; grid-template-columns: 1fr 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 3mm; }
.mc { border: 1.3px solid #9fa8da; border-radius: 2.5mm; background: #fff; padding: 2.4mm 3mm; display: flex; flex-direction: column; gap: 1.2mm; }
.mc h3 { margin: 0 0 .5mm; font-size: 13pt; color: #283593; display: flex; justify-content: space-between; align-items: baseline; }
.mc h3 .sem { font-size: 8pt; font-weight: 700; color: #fff; border-radius: .8mm; padding: .2mm 1.6mm; }
.live { background: #2e7d32; } .snap { background: #00838f; } .calc { background: #ef6c00; } .glob { background: #6a1b9a; }
.mc p, .mc li { font-size: 10.2pt; line-height: 1.55; margin: 0; }
.mc ul { margin: 0; padding-left: 4.8mm; } .mc li { margin: .8mm 0; }
.mc pre { font-size: 8.8pt; margin: 1mm 0; }
.mc .fl { display: grid; grid-template-columns: 15mm 1fr; gap: .8mm 2mm; font-size: 9pt; background: #f5f6fb; border-radius: 1.5mm; padding: 1.5mm 2mm; }
.mc .fl b { color: #283593; }
.mc .pit { margin-top: auto; border-top: 1px dashed #e0a0a0; padding-top: 1.5mm; font-size: 9.4pt; color: #9a2f2f; line-height: 1.45; }
'''


def mc(title, sem_cls, sem, desc, code, uses, pit, files='', test=''):
    return f'''<div class="mc"><h3>{title}<span class="sem {sem_cls}">{sem}</span></h3><p>{desc}</p><pre>{code}</pre>
<ul>{''.join(f'<li>{u}</li>' for u in uses)}</ul>
<div class="fl"><b>ファイル</b><span class="mono" style="background:none">{files}</span><b>テスト</b><span>{test}</span></div><div class="pit">注意：{pit}</div></div>'''


cards = [
    mc('① 同じパスを参照する', 'live', '常に同じ値', '共有項目は 1 か所だけに保存し、他の画面は同じパス（絶対パス "/report…"）で表示する。編集できる画面は <code>OWNERSHIP</code> の主画面だけ。',
       '&lt;NumF path="/report.cathRecord.exam.fluoroTime" /&gt;\n// J-PCI タブ：ownerOf() の owner に pci が無い\n// → useField が readOnly・ref を返す（参照表示）',
       ['定義 24 件（model/ownership.ts）：患者属性・施行日・危険因子・透視時間・Hb・Cr・血行動態・LVG 値・SYNTAX など', '参照欄は「〇〇で編集 →」（RefLink）で主画面へ'],
       'OWNERSHIP は前方一致。パスの名前を変えたら定義も直す。主画面に入れ忘れると全画面で編集できる', 'model/ownership.ts・form/FormContext.tsx・form/fields.tsx（RefLink）', 'FE-MOD-06（ownerOf）'),
    mc('② 連動する配列', 'live', '数を一緒に変える', '同じ番号 N が同じ対象を指す 2 つの配列を、追加・削除で一緒に増減させる。',
       '&lt;AddRowBtn path="pressure" max={LIST_MAX.pressure}\n  create={createPressureCol} linked={IVUS_LINK} /&gt;',
       ['pressureIvus.pressure[N] ⇔ pressureIvus.lesions[N]', '読込時は fitPair で数をそろえ、病変名を Pressure 側に一本化'],
       '連動は画面のボタンだけ。サーバーや他のコードで片方だけ変えると番号がずれる', 'form/repeat.tsx・screens/PressureIvus/PressureIvusScreen.tsx・model/defaults.ts（fitPair）', 'FE-LST-06'),
    mc('③ 描画時に計算', 'calc', '保存しない', '他の項目から求まる値は保存せず、表示のたびに計算する（<code>Calc</code> 部品・utils/calc.ts・clinical.ts）。',
       'const b = bsa(body.height, body.weight)\n&lt;Calc label="BSA" value={b} unit="m²" /&gt;',
       ['年齢・BSA・BMI・手技時間・D2B・PCI 後の経過日数・JCS 区分・J-CTO・HBR・CREDO', '一方、LVG 指標・病変枝数・CTO スコアは「算出／反映」ボタンで保存値に書く（④と同じ扱い）'],
       '計算値は監査ログ・API に出ない。集計・報告書は同じ関数を呼んで再計算する', 'utils/calc.ts・utils/clinical.ts・utils/date.ts・form/fields.tsx（Calc）', 'FE-CAL-01〜06・FE-CLN-01〜06'),
    mc('④ 写す（コピー・取込）', 'snap', 'その時点の値', 'ボタンや作成時に値を写す。写した後は別のデータ（元を直しても変わらない）。',
       "app.form!.setMany([\n  ['report.cathRecord.labs', prev.cathRecord.labs], …])",
       ['同じレポート内：アプローチ反映・QCA 取得・CAG コメント・施行日を反映・新規作成時の主治医/紹介医', '他のレポートから：前回からコピー・過去の CAG 所見/Comment・前回 PCI 病変を取込'],
       '写した値は保存するまで draft のみ。QCA 取得は病変名の一致に頼る', 'LabsPanel・CatheterPanel・PastCopy・LesionTabs・ConferenceScreen・MaceScreen・RestudyScreen', '未テスト（画面の処理）'),
    mc('⑤ 他のレポートを読む', 'snap', '一覧の値', '<code>app.reports</code>（refresh で取得した一覧）から同じ患者の過去の検査を探して使う。',
       "app.reports.filter(r =&gt; r.patientRef === d.patient.id\n  &amp;&amp; r.id !== d.report.id)",
       ['カテ履歴（PatientHeader）・前回からコピー・過去の CAG・Restudy の前回 PCI・カンファの当院 PCI 歴・集計', '一覧には画像本体が無い（Remote の GET /reports）'],
       '一覧は保存・refresh の時点の値。他端末の保存は再取得まで見えない', 'state/AppContext.tsx（refresh）・PatientHeader・StatsScreen', '未テスト'),
    mc('⑥ アプリ全体の状態', 'glob', 'Context', 'レポートを越えて共有する値は Context で配る。',
       'useApp()          // AppContext：保存先・利用者・一覧・draft\nuseOptionList(cat) // OptionsContext：選択値\nuseLang()          // i18n：表示言語',
       ['選択値マスタ・マスタ・ログイン利用者と権限（can）・表示言語・保存先の設定', 'Ctrl+S（App.tsx）で save()'],
       'AppContext の値が変わると、それを使う画面がすべて再描画される（draft は 1 つの大きなオブジェクト）', 'state/AppContext.tsx・form/OptionsContext.tsx・i18n/index.tsx', 'FE-OPT（選択値の候補）・FE-I18（翻訳）'),
]
body_a = '<div class="g">' + ''.join(cards) + '</div>'
html_a = page('共有データの概念図', '画面と画面、レポートとレポートの間でデータを共有する 6 つのしくみ：意味（常に同じ／写し／計算）・コード・使い所・注意', 'DV-SDC', body_a,
              '①② は「常に同じ値」（1 か所に保存）、③ は保存しない、④⑤ は「写し」、⑥ はアプリ全体の Context。コードはソースを要約したもの。', CSS_A)
print(to_pdf('06a_共有データ概念図_開発者', html_a))

# ================= 6b 構造図：Context の木と状態の置き場所 =================
H = f'''graph [fontname="{F}", fontsize=11, bgcolor="transparent", nodesep=0.25, ranksep=0.32];
 node [fontname="{F}", fontsize=9.5, shape=box, style="rounded,filled", fillcolor="#ffffff", color="#7986cb", margin="0.12,0.05"];
 edge [fontname="{F}", fontsize=8.5, color="#7f8bb5", fontcolor="#283593", arrowsize=0.6];'''
TREE = dot_svg(f'''digraph G {{ {H} rankdir=TB; ranksep=0.42; node [fontsize=11];
 m [label=<<B>main.tsx</B><BR/><FONT POINT-SIZE="8">i18n.start(savedLang)</FONT>>, fillcolor="#eef0fb"];
 ap [label=<<B>&lt;AppProvider&gt;</B>　Ctx：AppApi<BR/><FONT POINT-SIZE="8">useApp()</FONT>>, fillcolor="#ffe0b2", color="#ef6c00"];
 op [label=<<B>&lt;OptionsProvider&gt;</B><BR/><FONT POINT-SIZE="8">Map&lt;カテゴリコード, OptionCategory&gt;</FONT>>, fillcolor="#e8f5e9", color="#43a047"];
 app [label=<<B>App</B><BR/><FONT POINT-SIZE="8">画面の切替・Ctrl+S・確認ダイアログ</FONT>>, fillcolor="#eef0fb"];
 oth [label=<<B>FormProvider の外</B><BR/><FONT POINT-SIZE="8">LoginScreen（authRequired）<BR/>ReportList・StatsScreen（list・stats）<BR/>TopBar・SideNav・PatientHeader</FONT>>, fillcolor="#f5f5f5", color="#9e9e9e"];
 fp [label=<<B>&lt;FormProvider api={{app.form}}&gt;</B><BR/><FONT POINT-SIZE="8">FormContext：value・original・set・readOnly・screen</FONT>>, fillcolor="#fff3e0", color="#ef6c00"];
 scr [label="入力画面（10）\\nRECORD_SCREENS[screen]"];
 sc [label=<<B>&lt;Scope path="/report.cathRecord"&gt;</B><BR/><FONT POINT-SIZE="8">ScopeContext：相対パスの起点（入れ子可）</FONT>>, fillcolor="#fff8e1", color="#c9a227"];
 f [label=<<B>TextF・NumF ほか</B><BR/><FONT POINT-SIZE="8">useField(path)・useOptionList(cat)</FONT>>, fillcolor="#e3f2fd"];
 m -> ap -> op -> app; app -> oth [style=dashed]; app -> fp -> scr -> sc -> f;
 f -> op [style=dashed, label="選択肢", constraint=false]; f -> fp [style=dashed, label="値", constraint=false];
}}''')

ST = [
    ('draft・original・isNew', 'React state（AppContext）', 'form.set・loadDraft', '全画面（FormContext 経由）', 'レポートを開いている間。リロードで消える'),
    ('patients・reports・masters', 'React state', 'refresh()', '一覧・集計・カテ履歴・過去からのコピー', '保存・切替のたびに再取得'),
    ('optionCategories', 'React state → OptionsContext', 'refresh・saveOptionCategory', '選択式の入力部品', '同上'),
    ('pending・highlight・confirmState', 'React state', 'guard・resolvePending・confirm', 'App.tsx のダイアログ、useField', '一時的'),
    ('user・トークン', 'React state・tokenRef', 'login・logout・onUnauthorized', 'can()・アダプター', 'タブを閉じるまで'),
    ('ログイン情報', 'sessionStorage <code>cath.auth:URL</code>（Local は <code>cath.auth:local</code>）', 'saveSession', '起動時に me() で確認', 'タブを閉じるまで'),
    ('保存先の設定', 'localStorage <code>cath.storageSettings</code>', 'SettingsDialog', 'createAdapter（config.js の storageLock が優先）', '端末に残る'),
    ('表示言語', 'localStorage <code>cath.lang</code>', 'LangSwitch', 'translator', '端末に残る'),
    ('デモのデータ', 'localStorage <code>cath.patients・reports・masters・optionMasters・audit・seeded</code>', 'LocalStorageAdapter', '同', '端末に残る（約 5MB）'),
    ('本番のデータ', 'MongoDB 6 コレクション', 'routes/api.ts', 'RemoteStorageAdapter', '永続。バックアップ対象'),
    ('利用者の定義', 'users.json（サーバー）', '管理者（ファイル編集）', 'auth.ts（起動時に読込）', '再起動で反映'),
    ('ログイン失敗の回数', 'サーバーのメモリ（LoginThrottle）', 'authApi', '同', '再起動で消える'),
]
st_rows = ''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{d}</td><td>{e}</td></tr>' for a, b, c, d, e in ST)

CSS_B = '''
.g { height: 100%; display: grid; grid-template-columns: 122mm 1fr; gap: 4mm; }
.right { display: flex; flex-direction: column; gap: 2.6mm; min-height: 0; }
'''
body_b = f'''<div class="g">
<div class="panel"><h2>A．Context（共有の器）の入れ子</h2><div class="fig">{TREE}</div>
  <div style="font-size:8.4pt;color:#4a5d66;line-height:1.45">共有の器は 4 つ：<b>AppContext</b>（全体）・<b>OptionsContext</b>（選択値）・<b>FormContext</b>（編集中の値）・<b>ScopeContext</b>（相対パス）。表示言語は i18n モジュールが持ち、<code>useLang</code> で購読する。</div></div>
<div class="right">
  <div class="box"><h3>B．状態の置き場所と寿命</h3>
    <table class="t"><tr><th>状態</th><th>置き場所</th><th>書く</th><th>読む</th><th>寿命</th></tr>{st_rows}</table></div>
  <div class="box"><h3>C．共有項目（OWNERSHIP）の構造</h3>
    <table class="t"><tr><th>主画面</th><th>件数</th><th>パス（前方一致）</th><th>参照する画面</th></tr>
      <tr><td>患者情報入力・カテ記録</td><td class="n">5</td><td>patient.patientId・name・kana・sex・birthDate</td><td>全画面のヘッダ</td></tr>
      <tr><td>患者情報入力</td><td class="n">2</td><td>patient.infection・pastHistory</td><td>カンファレンス</td></tr>
      <tr><td>カテ記録・患者情報入力（＋PCI）</td><td class="n">3</td><td>report.header.studyDate・cineNo・pciNo</td><td>全画面のヘッダ</td></tr>
      <tr><td>カテ記録</td><td class="n">10</td><td>report.cathRecord.exam.fluoroTime・contrast・risk・labs.cbc.Hb・labs.admission.Cr・labs.hbs・labs.hcv・body・hemo・prognosis</td><td>PCI（J-PCI）・カンファレンス</td></tr>
      <tr><td>CAG/LVG</td><td class="n">4</td><td>report.cagLvg.cag.syntax・euro・japan・lvg.values</td><td>PCI（基本）・カンファレンス</td></tr></table></div>
  <div class="box"><h3>D．設計上の注意</h3><ul>
    <li>draft は 1 つの大きなオブジェクト。<code>setAt</code> は経路上のオブジェクトだけを作り直す（他は同じ参照）が、Context の値が変わるため利用画面は再描画される</li>
    <li>他端末の保存は refresh まで見えない（一覧・過去からのコピーは古い値のことがある）</li>
    <li>端末に残る localStorage はデモと設定のみ。本番は config.js で Remote に固定する</li></ul></div>
</div></div>'''
html_b = page('共有データの構造図', '共有の器（Context）の入れ子、状態の置き場所と寿命、共有項目の定義', 'DV-SDS', body_b,
              'キー名・関数名はソースのもの（state/AppContext.tsx・auth/session.ts・storage/・i18n/index.tsx・model/ownership.ts）。', CSS_B)
print(to_pdf('06b_共有データ構造図_開発者', html_b))
