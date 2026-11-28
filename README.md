# 電子書籍リーダー v4.4-PWA.1（試験版）
基準: 電子書籍リーダー v4.4試験版 2026-11-22。初回の旧本棚移行は対象外。既存の組版・保存処理を維持。元のフォント・ライブラリのライセンス記載はHTML内に維持。
## 配布
専用GitHub Pagesのルートに index.html, manifest.json, sw.js, icons/ を配置。HTTPSで開く。EPUB原本は公開しない。旧版は別途保全する。
## 更新
新しいバージョンごとにHTMLの meta epub-reader-pwa-version、表示版数、sw.js の VERSION を揃え、全ファイルを一括配布する。既存画面を閉じるまでは旧Service Workerを使用する。更新失敗時は旧キャッシュを維持する。IndexedDB・localStorageの削除は行わない。復旧時は正常版のコードを新しい版番号で再配布する。
## 検査
オンライン初回起動→本棚にEPUBを登録→機内モードで再起動・読書→設定・位置確認→更新後再確認。端末ストレージはOSの都合で削除される可能性があるため原本を別途保存する。

## GitHub Pages の公開手順
Settings → Pages → Source を GitHub Actions に設定。main の更新時に専用ワークフローが分割済みリリースを復元し、SHA-256 を照合して配布する。Actions で Publish EPUB reader の結果を確認する。手動再実行も可能。現在の試験版は機械検査済み、実機検査は未実施。
