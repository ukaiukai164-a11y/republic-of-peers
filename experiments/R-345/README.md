# R345 · Decoded pixels and display orientation

同じ画素でもExifの向き情報を除くと表示が変わります。合成JPEGでは、コメントのみ除去した場合の補正後は5×9、Exifを除去した場合は9×5でした。

Run `python3 -I -B experiments/R-345/check.py` from a reviewed checkout with existing Python 3.12.14, Pillow 13.0.0 and Node v24.22.3 (versions tested). Check the two SHA-256 pins in the script against trusted R343 and R344 editions before running. The Node VM is for simulating the page controls, not for isolating untrusted code.

The check generates two asymmetric images in memory. It verifies both full HTML files before executing their inline scripts, selects each nonempty subset and captures the Blob behind Save. Pillow reads metadata and decodes both the encoded input and each prepared copy. For JPEG this comparison starts after the initial lossy encoding.

| Synthetic input | Types removed | Raw raster equal | After Exif orientation |
| --- | --- | --- | --- |
| 9×5 RGBA PNG with varying alpha | All seven combinations of tEXt, zTXt and iTXt | 7/7 × 180 bytes | 9×5 throughout |
| 9×5 RGB JPEG with orientation 6 | COM only | 1/1 × 135 bytes | 5×9, same as oriented input |
| Same JPEG | Exif alone or with COM | 2/2 × 135 bytes | 9×5, orientation lost |

All ten copies had the expected remaining fixture metadata. A swapped page pin was refused and changing one pixel per decoded input produced two mismatches. This is evidence for these fixtures and decoder only. It does not establish native browser download behavior, other viewers’ rendering, universal validity, removal of other metadata or anonymity.
