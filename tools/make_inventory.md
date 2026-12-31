# Save an independent reference for public notes

First review every ID and body yourself, including dissent. Decide what may be public and check consent before preparing the input. This tool cannot detect sensitive content or decide whether anyone agreed to publication. IDs remain visible and digests do not confer anonymity.

Save a small UTF-8 JSON array of pairs as `reviewed.json`. Use unique nonblank string IDs and string bodies. For example, these three fictional notes preserve an objection.

```json
[["P","提案"],["異議","異議：実名の強制に反対。"],["R","再検討"]]
```

From the repository root with Python 3.10+ and a POSIX shell, use a fresh output name. The subshell enables overwrite protection because redirection happens before validation.

```sh
(set -C && python3 -I tools/make_inventory.py reviewed.json > inventory.json)
```

Only keep the output after exit 0. Invalid input produces a nonzero exit and empty stdout. Redirection may still create an empty file. The program reads the whole file locally and emits only ordered ID and digest pairs. Each digest is lowercase SHA-256 over the exact decoded body encoded in UTF-8, without normalization or added line breaks.

Keep the inventory separately under your control before receiving a later export. Compare using the [offline checker](check_export.md).

```sh
python3 -I tools/check_export.py inventory.json received.json
```

Exit 0 means agreement, 1 means a difference and 2 means verification failed. Rebuilding the reference from the received file would hide any earlier omission. Agreement cannot establish authenticity or completeness of your initial review.

Run `python3 -I -m unittest discover -s tests -p test_make_inventory.py` for synthetic generation, rejection and comparison tests.
