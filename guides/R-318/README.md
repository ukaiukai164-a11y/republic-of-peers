# 公開前の確認 · Offline draft check

信頼できる index.html を保存し、通信を切って開きます。下書きを貼り付けるかファイルを選び「確認」を押します。結果は種類別の件数だけです。「消去」してタブを閉じます。元ファイルは変わりません。

Verify the page independently. Use a trusted offline browser with extensions disabled. Paste plain text or select one local UTF-8 file, then Check. A new selection replaces typed text. Editing switches back to text. Empty, blank, malformed UTF-8 files, NUL, unpaired surrogates or more than 65,536 bytes are refused. Pasted text is measured after browser newline conversion. Avoid cloud files and synced clipboards. Clear cannot erase OS history, clipboard, keyboard, picker or device traces.

One explicit scan replaces four manual pattern searches in this model. Counts are non-overlapping within each category and may overlap between categories. No measured time or user adoption.

- Email-like ASCII substrings with a dotted domain and alphabetic suffix. Example addresses count too.
- HTTP(S) authority with 1–512 userinfo characters before @. A username alone can trigger both categories.
- Uppercase PEM private key headers, bare or RSA, EC, DSA, OPENSSH or ENCRYPTED.
- API key (apikey, api_key, api-key), access_token or password followed by optional horizontal space and = or colon, Bearer with a value, or ghp_ and github_pat_ prefixes. Even documentation can trigger these.

No credential validation. Obfuscation, international addresses, other token formats and identifying prose can be missed. Inspect the original and verify permission independently. No automatic edits, AI or posting. Run `node check.cjs` beside the HTML for synthetic simulated DOM tests only. Native browser behavior remains untested.
