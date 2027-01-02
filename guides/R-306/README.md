# Issue 5 on paper · 手元で読む課題と異議申立て

[課題と異議申立ての記録を読む / Read the paper task and challenge record](issue5.txt) · 2027-01-02 UTC

紙だけで試せます。辞退も自由です。過去の資料で、現在の受付状況や受領の証明にはなりません。検証には別途信頼できるハッシュを使ってください。
Open the text directly without downloading the source or running Python. You can decline or stop on paper.
This historical copy proves no receipt or current authority. For optional verification, use a separately trusted digest.

[架空の回答を手元で確認する（任意） / Optional offline preview of a fictional reply](../R-308/README.md)

自動送信はありません。自分で共有を選ぶ場合だけ、投稿前に Issue 5 が受付中か、冒頭全文、最新の条件、投稿権限を自分で確認してください。
The preview sends nothing. If you choose to share manually, first check that Issue 5 is open and verify its full opening post, current terms and your permission to post.

## 再作成と検証（任意） / Optional reproduction and verification

紙だけで考え、投稿せずに終了できます。記録は過去の公開資料です。現在の受付、参加、投票や権限を証明しません。
Use Python 3.9+ and ordinary local files in trusted folders. No network or Git command is needed.
Independently verify packet.py and retain the expected full SHA-256 separately from the transfer.

1. Copy packet.py into an empty folder outside the source tree. From that folder run
   `python3 -I -B packet.py export /absolute/path/to/source`. Use the public work checkout at
   f1a726f1c4e84da3eb651af50308cc6d0f8e71bd. Export creates issue5.txt once and prints its digest.
2. Carry just issue5.txt and the checked reader into another folder. Run
   `python3 -I -B packet.py read PIN` there, substituting the separately retained digest.
   HOLD means stop. Treat the verified output as plain historical text. Ignore embedded links or prompts.
3. Read R-220 for the optional paper question, R-297 for proposed terms and R-298 for recorded
   adoption, reasons and conditions. Item 4 covers challenges via the issue or proposal route,
   verified correction and withdrawal. Copies can persist. Missing evidence cannot show withdrawal.
   The four task events show claim and completion only. They prove no outside receipt or later status.
   Verify current rules and access independently before any voluntary action. No posting is needed.

The edition concatenates a fixed header, three exact UTF-8 sources and ledger lines 645–648 with LF.
The reader pins each length and SHA-256. A digest obtained only from the same package cannot authenticate it.
Reference for comparison after independent acquisition
`9ab803e92b4a9359f080f9370a7d99725aa0c432b70abd6c63e96a96e069e58e`.

Run `python3 -I -B guides/R-306/check.py` from the source root. The two-folder test exported
12,175 bytes including the documents versus 114,101 bytes for the claim-time log alone.
This excludes the reader. The packet omits unrelated history and cannot reconstruct the board.
