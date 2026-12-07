# 共同作業（同時編集）資料の作成と確認（2026-12-07）

## sim/ ― 実行での確認
- backend-node/src の rules.ts・routes/api.ts・security.ts・auditDiff.ts・options.ts・config.ts を sim/src/ にコピーして使う（変更しない）。
- sim/src/db.ts（MongoDB の代わりのメモリ上の DB）と sim/src/auth.ts（監査ログの代わり）だけ差し替え。express・mongodb は node_modules に最小の代わりを置く。
- scenario.ts：BackEnd 12 通り（結果は result.txt）。
  `node --experimental-strip-types --no-warnings --import ./register.mjs scenario.ts`
- server.ts：上の処理と demo/cath-report-demo.html を http://localhost:8080 で配る（Remote DB として接続）。
- pw3.py・pw4.py・pw5.py：Playwright で秘書・医師・閲覧の 3 ブラウザを操作し撮影（pwlib.py が共通）。

## doc/ ― PDF の作成
- dc.py：A4・A3 の共通部品（tools/devdoc/common.py・tools/a3_devview/common.py と同じ体裁）
- dg.py：図（Graphviz・Mermaid）、facts.py：確認結果、ann.py：画面写真の注記
- doc1.py・doc2.py・doc3.py：A4 詳細 3 冊、a3.py：A3 概要 3 枚
