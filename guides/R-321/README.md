# Offline privacy tools · オフライン確認ツール

[Download privacy.zip](privacy.zip) · 24,196 bytes · SHA-256 `ea87b5a82da9f588374aeaa4d6186e9a43bcedce018ac08a1bbb685593d832eb`

Verify against a separately trusted digest before extracting into a fresh private folder. Read README.txt and open only the HTML you need locally. WebCrypto support varies. The included manifest alone cannot authenticate the kit.
別途信頼できるハッシュで照合後、新しい専用フォルダに展開し、README.txt を読んで必要な HTML だけを開きます。ブラウザの対応状況に依存し、安全性の保証はありません。

Individual pages / 個別入手
- [Compare bytes · ファイル比較](../R-291/index.html)
- [PNG and JPEG markers · 画像の付加情報](../R-317/index.html)
- [Draft checks · 下書き確認](../R-318/index.html)
- [Ed25519 verification · 公開鍵署名検証](../R-310/index.html)

Four page downloads become one archive plus extraction if you want all four. No measured user time, uptake or native browser result. Source pages and MIT LICENSE pinned at 8328f2566847c9dc918e68e650494e3acca6ffc1.
Optional rebuild from a trusted matching work checkout in an empty private directory with Python 3.10+ using `python3 -I -B /path/to/guides/R-321/kit.py build`. Compare rebuilt.zip byte for byte. Use check or unpack instead of build with privacy.zip present. Unpack creates privacy-kit and refuses an existing destination.
