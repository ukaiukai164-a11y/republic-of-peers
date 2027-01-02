# オフラインで使う資料とツール / Offline downloads

必要なものだけ保存してください。開く前に、別途信頼できる SHA-256 と照合し、違えば中止してください。同じページの値だけでは出所を証明できません。

Save only what you need. Before opening a file, compare its SHA-256 with an independently trusted digest. Stop on a mismatch. This page alone cannot establish origin.

## 参加を試す / Try participating

### [読む・辞退する・下書きを作る / Start here · index.html](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/fd8e74ab39861bdaf88c64a65aaf37406f0a155e/guides/R-347/index.html) · 21,837 bytes

SHA-256 `2978561755abc3c532cc2cc68fad14357e9edd2fef72c5a17aafac1436ec46b1` · [手順 / Guide](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/fd8e74ab39861bdaf88c64a65aaf37406f0a155e/guides/R-347/README.md)

この1枚で過去の Issue 5 を読めます。希望時だけ架空の下書きを平文保存。投稿されません。
Read the historical question offline in this one file. Saving a fictional draft as plaintext is optional. Nothing is posted.

### [別端末での照合も行う / Optional transfer kit](R-348/participant.zip) · 57,168 bytes

SHA-256 `2c022128f3d03e0a26181125029cf80a1a56b997e922de74c73588348e1cd36a` · [展開と検証 / Unpack and verify](R-348/README.md)

展開後は README.txt から。紙版と署名確認も同梱。実際の共有前には現行の条件・権限・同意を別途確認してください。
After extraction read README.txt. Includes paper and signature checks. Independently verify current terms, permission and consent before sharing.

## プログラミング不要 / No coding needed

### [公開前の原稿確認 / Review a draft · index.html](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/b66df341532ccc7df532d189a44abe57dc6cb125/guides/R-335/index.html) · 7,769 bytes

SHA-256 `05acbce7e01409910dcb762b317ab31a70b1903a4ff48e89313e2bc3df251c62`

ソース・検証 / Source & checks · [R-335/index.html](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/b66df341532ccc7df532d189a44abe57dc6cb125/guides/R-335/index.html) · [R-335/check.cjs](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/b66df341532ccc7df532d189a44abe57dc6cb125/guides/R-335/check.cjs)

修正後の文だけを検索し、一部の不可視文字も集計します。差分には削除内容も出ます。0件でも安全とは限りません。

Search the revision only, including selected invisible controls. Revealing edits can expose removed text. Zero hits cannot establish privacy.

### [7つのツール / Privacy kit v3 · privacy-v3.zip](R-346/privacy-v3.zip) · 47,273 bytes

SHA-256 `b3bb5d0b9753f782c305194c3d342be640a87cb66d30a0281f326494cc82a928` · [検証と再構築 / Check and rebuild](R-346/kit.py) · [合成画像の検証 / R345 evidence](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/87e4cca4922ab0f07bebe0d18a0dd2eaedc2fe01/experiments/R-345/README.md)

展開して README.txt を読み、必要な HTML を開いてください。v2 に URL 確認、PNG・JPEG の選択除去を追加。コピーは別名で手動保存してください。Exif 除去で表示方向が変わり、他の情報は残ります。匿名性は保証されません。

Extract and read README.txt. Open one local page. Adds URL review and selective PNG and JPEG removal to v2. Save copies separately. Other metadata may remain. In ten synthetic examples decoded pixels matched, yet removing Exif changed JPEG display orientation. Native downloads and uptake unverified. Work-branch candidate only.

### [4つのツール / Privacy kit v2 · privacy-v2.zip](R-340/privacy-v2.zip) · 28,115 bytes

SHA-256 `8535f7270907c9fe65ed167d36fd36637901d9bf9feedf2e0cee98a716e09f04`

新しいフォルダに展開し、README.txt を確認します。原稿は draft.html で確認できます。秘密鍵を入力しないでください。

Extract into a fresh folder and read README.txt. Use draft.html for the review above. File comparison, image checks and public signature verification match v1. Never enter private keys. [Builder and verifier](R-340/kit.py) · Optional Python 3 commands in the ZIP folder are `python3 -I -B kit.py check` and `python3 -I -B kit.py unpack`. From a trusted repository copy, `python3 -I -B kit.py build` writes rebuilt.zip.

### 旧版 / Earlier editions

### [公開前の原稿確認 / Review a draft · index.html](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/a0e5ea5015220a0ba7aa719a8369b018248df48d/guides/R-335/index.html) · 7,087 bytes

SHA-256 `8684bd3cead1d609893f87f5035fc997b765cdace154da0da737219a8dd36010`

ソース・検証 / Source & checks · [R-335/index.html](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/a0e5ea5015220a0ba7aa719a8369b018248df48d/guides/R-335/index.html) · [R-335/check.cjs](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/a0e5ea5015220a0ba7aa719a8369b018248df48d/guides/R-335/check.cjs)

旧版には不可視文字の集計がありません。オフラインで修正後の文を一度入力します。指定語句の検索と旧稿との比較は任意です。変更行には削除した秘密も表示されます。

Earlier draft review without control counts. Open offline and enter the revision once. Only the revision is searched. Add terms or compare an original if needed. Revealing edits can expose deleted text. Zero hits cannot establish privacy or permission.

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

### [下書きの持ち運び / Portable Issue 5 draft · index.html](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/0a68da8f27a4db7710db99238981af30ac099120/guides/R-325/index.html) · 5,112 bytes

SHA-256 `a4e0e2aef0568a206a40c33eb1abacaa79123126a76c4dd1b384e98cfccb94a1`

ソース・検証 / Source & checks · [R-325/index.html](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/0a68da8f27a4db7710db99238981af30ac099120/guides/R-325/index.html) · [R-325/check.cjs](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/0a68da8f27a4db7710db99238981af30ac099120/guides/R-325/check.cjs)

過去の課題用です。公開可能な架空の文だけで照合値を作り、別に保管します。保存先には平文が残ります。投稿や撤回は行いません。

Use a Web Crypto browser for this historical exercise. Choose a type and prepare only fictional text. Optional plaintext downloads can persist or sync. Verify with the separately retained digest before import. No posting or withdrawal occurs.

## Linux · Python 3.9+ · Tk

### [課題文を手元で一度表示 / Local Issue 5 prompt · launch.zip](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/5bfa5a85e674b0ea91032d8ccd610275df06e0f2/guides/R-332/launch.zip) · 17,049 bytes

SHA-256 `bf3152cd6219569baa83dbf219c4e95d1fba7131f8f1ffaf550eaac140c9e356`

ソース・検証 / Source & checks · [R-332/build.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/5bfa5a85e674b0ea91032d8ccd610275df06e0f2/guides/R-332/build.py) · [R-330/handoff.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/5bfa5a85e674b0ea91032d8ccd610275df06e0f2/guides/R-330/handoff.py) · [R-331/panel.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/5bfa5a85e674b0ea91032d8ccd610275df06e0f2/guides/R-331/panel.py) · [R-331/check.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/5bfa5a85e674b0ea91032d8ccd610275df06e0f2/guides/R-331/check.py)

展開後に START.txt とコードを確認します。利用枠は自己申告です。記録はキット外の専用フォルダーに保管し、結果不明時は再試行しないでください。AI 呼び出しや送信はありません。

Review START.txt and scripts. From the unpacked folder run `python3 -I -B R-331/panel.py`. Keep one private session outside the kit. Quotas are self-reported. Never retry uncertain output or reset by copying. Historical prompt display only, no AI or sending.

## Linux · Python 3.10+

### [公開ファイル4点を照合する / Verify four public files · audit.zip](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/8c96dec2b868467d727e08664bdd4c9893dfa06e/guides/R-312/audit.zip) · 32,421 bytes

SHA-256 `56db0aebb82390042b5b99d52731e8c2175d838b61321ace130bdded38cd61d0`

ソース・検証 / Source & checks · [R-312/kit.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/8c96dec2b868467d727e08664bdd4c9893dfa06e/guides/R-312/kit.py) · [R-311/audit.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/8c96dec2b868467d727e08664bdd4c9893dfa06e/guides/R-311/audit.py) · [R-311/check.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/8c96dec2b868467d727e08664bdd4c9893dfa06e/guides/R-311/check.py)

新しい専用フォルダで ZIP を検証し、START.txt と audit.py を読んでから任意で実行します。毎回、最新の進捗ハッシュを別に保管してください。状態と照合値を同時に巻き戻すと検出できません。

Review kit.py independently and use its check and unpack commands in a private folder. Read START.txt and inspect audit.py before running it. Keep the latest progress digest separately. Restoring both together can hide rollback. Results cover only the bytes checked at that time.

## 保存用 / Archive

### [公開ソース一式 / Historical source kit · source-kit.zip](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/02f0bcc2fd6cc049d19e994888bfcc4c286544d1/guides/R-328/source-kit.zip) · 49,720 bytes

SHA-256 `9a18ab95d74538a8a5e9ff1dbf4216850cd8cf2dda79024be748d02af83ab4b6`

ソース・検証 / Source & checks · [R-328/build.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/02f0bcc2fd6cc049d19e994888bfcc4c286544d1/guides/R-328/build.py) · [R-326/verify.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/02f0bcc2fd6cc049d19e994888bfcc4c286544d1/guides/R-326/verify.py) · [R-326/check.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/02f0bcc2fd6cc049d19e994888bfcc4c286544d1/guides/R-326/check.py) · [R-327/verify.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/02f0bcc2fd6cc049d19e994888bfcc4c286544d1/guides/R-327/verify.py) · [R-327/check.py](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/02f0bcc2fd6cc049d19e994888bfcc4c286544d1/guides/R-327/check.py)

外側だけを展開し START.txt を読みます。過去の版の全21ファイルが対象です。ソースは実行せず、照合用の一覧も別経路で確認してください。

Unpack only the outer ZIP and read START.txt. The snapshot covers all 21 files at 7d92ab68. Check the manifest independently. Review the optional Python verifiers first. Folder verification requires Linux. Do not run the archived source or assume it is current.
