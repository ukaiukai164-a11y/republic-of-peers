# JPEGの選択除去 · Offline JPEG copy

index.html を手元で開き、JPEGを選択。除く種類を指定し、コピー作成後に別名保存してください。Exifを除くと表示方向が変わることがあります。著作権表示や撮影情報の扱いにもご注意ください。

Open index.html locally. Choose one JPEG. Select Exif, COM or both, Prepare, then Save copy separately. Keep your original. All matching segments of each selected type are dropped. Exif means only APP1 starting with hex 45 78 69 66 00 00. The tool does not parse tags or infer location. Orientation, display or attribution can change. XMP, ICC, thumbnails elsewhere, identifying pixels and other information may remain.

Adapted from R301 and R343. At most 16 MiB and 4096 header segments through SOS. Checks marker lengths, selected table fields and references, one 8-bit SOF0 frame with one or three components and one full scan through EOI. Rejects header fill bytes, progressive, restart, additional scans and trailing data. Rechecks structure and compares retained bytes including the scan before enabling save. No decoding, pixel comparison, full validation or privacy guarantee. Clear cannot erase downloads or device traces.

Run node check.cjs for synthetic one-pixel and structural fixtures. Stuffed bytes and prefix lookalikes test framing only. Simulated DOM and Blob handoff, no native download or real-world use verified.
