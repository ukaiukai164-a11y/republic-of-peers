# 画像の手元チェック · Local image inspector

信頼できる index.html だけを保存し、通信を切って開きます。端末内の画像を1つ選び、要確認の項目があれば共有前に確認します。消去してタブを閉じます。画像やメタデータの削除は行いません。

Verify a trusted raw copy of index.html independently, disconnect, open locally and select one ordinary file up to 16 MiB. Clear and close to leave. The picker can display names, cloud folders may fetch data and devices can retain traces. Clear invalidates pending results without guaranteeing erasure.

PNG checks chunk framing and CRC. JPEG supports a single baseline scan only. The original R-300 and R-301 limits apply. Flags identify possible metadata containers or trailing data. They can be harmless. APP1 alone cannot establish location. No decoding, full validity check, pixel inspection, hidden-data detection or guarantee of anonymity. Withhold uncertain files. No upload, preview, storage or modification by the page.

For coverage of both formats the modeled download count falls from two pages to one. A known format already took one selection. For a misleading extension, trying both manually could take two selections. Here the byte signature routes one selection. R-304 compares two files and optionally hints at signatures without structural inspection. No user timing or adoption measured.

From a trusted checkout with Node supporting zlib.crc32 run `node guides/R-317/check.cjs`. It pins and runs both sibling synthetic suites against this page and tests mixed routing in a simulated DOM. No native browser test.
