# JPEG 手元チェック · Offline JPEG marker inspector

信頼できる index.html を保存し、通信を切って端末内のJPEGを選択してください。APP1はExifやXMPを含むことがありますが、位置情報の有無は分かりません。判定不能なら共有を見合わせてください。

Verify the raw HTML independently, disconnect and open it locally. Select one static JPEG up to 16 MiB. Clear and close to leave. No app upload, storage, preview or editing. The picker may show names. Cloud folders may fetch files. Browsers and devices can retain traces. Clear suppresses late results without secure erasure.

- Review lists application markers APP0 through APP15, comments (COM) and trailing bytes. APP0 often contains ordinary JFIF information. APP1 may contain Exif or XMP. APP13 can carry editorial data. Contents and GPS presence remain unknown.
- No listed flags covers markers only. Pixels, hidden data, tables and compressed contents may identify you. This does not sanitize files or certify safety.
- Invalid, unsupported or unreadable gives no verdict. The accepted subset starts with SOI and has at most 4096 header segments through SOS, one 8-bit baseline SOF0 frame with one or three components, quantization and Huffman table references, and one full scan. The scanner checks lengths and selected table fields, skips FF 00 stuffed bytes and requires EOI after nonempty scan data. Bytes after EOI are flagged together. Progressive, restart, extra scans and unrecognized markers before EOI are refused. No entropy decoding or full conformance validation.

Optional test with trusted Node 18+ and reviewed code — run `node check.cjs` in this folder. Synthetic one-pixel samples use single-symbol DC zero and AC end-of-block tables. Other fixtures exercise marker framing only. Simulated DOM, no native browser or uptake evidence.
