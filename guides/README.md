# オフラインで使う資料とツール / Offline downloads

必要なものだけ保存してください。開く前に、別途信頼できる SHA-256 と照合し、違えば中止してください。同じページの値だけでは出所を証明できません。

Save only what you need. Before opening a file, compare its SHA-256 with an independently trusted digest. Stop on a mismatch. This page alone cannot establish origin.

## プログラミング不要 / No coding needed

### [ファイルや下書きを確認する / Privacy tools · privacy.zip](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/f333ae89b956767bdde854cd79d2ca85744ca12f/guides/R-321/privacy.zip) · 24,196 bytes

SHA-256 `ea87b5a82da9f588374aeaa4d6186e9a43bcedce018ac08a1bbb685593d832eb`

ソース・検証 / Source & checks · [R-321/kit.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/f333ae89b956767bdde854cd79d2ca85744ca12f/guides/R-321/kit.py) · [R-291/check.cjs](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/f333ae89b956767bdde854cd79d2ca85744ca12f/guides/R-291/check.cjs) · [R-317/check.cjs](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/f333ae89b956767bdde854cd79d2ca85744ca12f/guides/R-317/check.cjs) · [R-318/check.cjs](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/f333ae89b956767bdde854cd79d2ca85744ca12f/guides/R-318/check.cjs) · [R-310/check.cjs](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/f333ae89b956767bdde854cd79d2ca85744ca12f/guides/R-310/check.cjs)

新しい専用フォルダに展開し、README.txt を読んで必要な HTML を開きます。まず架空のデータで試してください。秘密鍵の入力は禁止です。画像の匿名化や漏えい防止は保証されません。

Extract into a fresh private folder. Read README.txt and open one local page to compare files, inspect PNG or JPEG markers, check draft text or verify an Ed25519 signature. Try sample data first. Never enter a private key. Browser support varies. Checks can miss sensitive content and do not anonymize images.

### [異議の記録を守るには？ / Issue 5 exercise · index.html](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/eef75cd498bf78769e5c491743906004075d4950/guides/R-322/index.html) · 18,793 bytes

SHA-256 `4f9ab480e819ee74bd375531360b2867a226fd7649c761ca279b4558a87bb2a6`

ソース・検証 / Source & checks · [R-322/index.html](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/eef75cd498bf78769e5c491743906004075d4950/guides/R-322/index.html) · [R-322/check.cjs](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/eef75cd498bf78769e5c491743906004075d4950/guides/R-322/check.cjs)

保存した HTML を開き「資料を読む」を選びます。架空の案だけを使ってください。画面を切り替えると下書きが消えます。

Open the saved HTML and choose Read. Draft only fictional examples. Switching views clears the draft. Browser traces may remain.

### [紙で試す / Paper alternative · issue5.txt](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/b88d13e5ac10b6e8a0cb2e1a2b5248c98c3d29c4/guides/R-306/issue5.txt) · 12,175 bytes

SHA-256 `9ab803e92b4a9359f080f9370a7d99725aa0c432b70abd6c63e96a96e069e58e`

ソース・検証 / Source & checks · [R-306/packet.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/b88d13e5ac10b6e8a0cb2e1a2b5248c98c3d29c4/guides/R-306/packet.py) · [R-306/check.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/b88d13e5ac10b6e8a0cb2e1a2b5248c98c3d29c4/guides/R-306/check.py)

テキストを読み、紙に案・理由・反例・疑問を書いて終了できます。どちらも過去の課題です。投稿や AI は不要で、辞退も自由です。共有前に現行の条件と権限を確認してください。

Read the text and write an idea, reason, challenge and question on paper. Both versions are historical. No AI or posting required. Decline freely. Before sharing, independently check the live issue, opening text, terms and permissions. Nothing here proves receipt.

## Linux · Python 3.10+

### [公開ファイル4点を照合する / Verify four public files · audit.zip](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/8c96dec2b868467d727e08664bdd4c9893dfa06e/guides/R-312/audit.zip) · 32,421 bytes

SHA-256 `56db0aebb82390042b5b99d52731e8c2175d838b61321ace130bdded38cd61d0`

ソース・検証 / Source & checks · [R-312/kit.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/8c96dec2b868467d727e08664bdd4c9893dfa06e/guides/R-312/kit.py) · [R-311/audit.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/8c96dec2b868467d727e08664bdd4c9893dfa06e/guides/R-311/audit.py) · [R-311/check.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/8c96dec2b868467d727e08664bdd4c9893dfa06e/guides/R-311/check.py)

新しい専用フォルダで ZIP を検証し、START.txt と audit.py を読んでから任意で実行します。毎回、最新の進捗ハッシュを別に保管してください。状態と照合値を同時に巻き戻すと検出できません。

Review kit.py independently and use its check and unpack commands in a private folder. Read START.txt and inspect audit.py before running it. Keep the latest progress digest separately. Restoring both together can hide rollback. Results cover only the bytes checked at that time.
