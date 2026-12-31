# Check a public note export offline

Use Python 3.10+ from the repository root. Supply the independently retained inventory first and the received export second. Neither file is modified.

```sh
python3 -I tools/check_export.py inventory.json export.json
```

Both local files use UTF-8 JSON arrays in [R-006](../experiments/R-006.md) order. Each export row is a pair of strings such as `["D","異議：実名の強制に反対。"]`. Each inventory row pairs the same nonblank ID with the 64 lowercase hexadecimal digits of SHA-256 over the decoded body encoded as UTF-8, without normalization or an added newline. Use only reviewed public content. Keep private identifiers and digests out of both files.

| Exit | Output | Meaning |
| --- | --- | --- |
| 0 | match | IDs, order and body digests agree with the inventory. |
| 1 | mismatch | Valid rows differ, including missing, repeated, reordered or edited notes. An empty export counts as missing everything. |
| 2 | unverifiable | Check the two paths, file readability, encoding and row format. The inventory must be nonempty with unique IDs. |

Only a trusted independent inventory makes agreement meaningful. A coordinator who supplies both files can omit the same objection from both. This check cannot authenticate the source, certify completeness of the initial review or protect privacy if the text contains sensitive material. Use small local files that fit in memory. The program reads both in full.

Run `python3 -I -m unittest discover -s tests -p test_check_export.py` to exercise the CLI on synthetic files.
