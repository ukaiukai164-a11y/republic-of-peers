# PNG 手元チェック · Offline PNG inspector

信頼できる index.html を保存し、通信を切って手元のブラウザで開きます。端末内のPNGを1つ選び、結果を確認します。消去してタブを閉じます。データの削除や匿名化は行いません。

Verify the raw HTML independently and open it offline. Select one static local PNG, up to 16 MiB and 4096 chunks through IEND. Review any flags before sharing. Clear and close to leave. The page displays fixed categories only and does not upload, store, render or modify the file. Pickers may show names, synced drives may fetch files and devices can retain traces. Clear suppresses late results without guaranteeing erasure.

- Review means eXIf, text (tEXt, zTXt or iTXt), tIME, other ancillary chunks including unknown ones, or bytes after IEND were found. Flags can be harmless. Trailing bytes are flagged as a group.
- No listed flags covers this scan only. It cannot establish safety or anonymity. Pixels, palette contents, steganography and identifying details inside compressed streams remain unchecked.
- Invalid, unsupported or unreadable gives no verdict. Checks include signature, framing, ASCII type and reserved bit, CRC, header fields, palette constraints, contiguous IDAT with some data and empty IEND. Unknown critical chunks are refused. No inflation, ancillary payload validation, full PNG conformance or authenticity test.

Optional test in this folder with trusted Node 22.2+ and reviewed code — `node check.cjs`. Synthetic chunks with computed CRCs exercise structure, including opaque dummy metadata. Simulated DOM only. Actual browser behavior and uptake are unknown.
