# PNGのテキスト除去 · Offline PNG text removal

index.html を手元で開き、PNGを選びます。除く種類を選び、コピー作成後に別名で保存してください。同じ種類の全件が対象です。著作権表示も失われ得ます。消去しても保存済みファイルや端末の記録は残ります。

Open index.html locally. Choose one PNG, select text types, Prepare, then Save copy to a new location. Each selected type loses every occurrence, including possible attribution. Keep your original. Clear releases the page’s pending copy. Saved files and device traces can persist.

Derived from R300. Maximum 16 MiB and 4096 chunks. Checks signature, framing, CRC, IHDR fields, palette constraints, consecutive IDAT and final IEND. Rejects unknown critical chunks, APNG markers, dSIG and trailing bytes. Rechecks structure and compares retained chunks byte for byte before enabling save. No decompression, text interpretation, complete ancillary validation or pixel comparison. Metadata including Exif, unknown extensions, hidden data and visible identifiers may remain. No privacy guarantee.

Run node check.cjs with Node supporting zlib.crc32. Synthetic indexed image with transparency and split IDAT, simulated DOM and Blob handoff only. Native download and actual use unverified.
