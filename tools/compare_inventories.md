# Compare two retained inventories privately

Use Python 3.8+ on Linux with local, stable, trusted directories.
Keep the terminal private. From the repository root run

```sh
python3 -I tools/compare_inventories.py earlier.json later.json
```

Supply two UTF-8 JSON inventories from make_inventory.py (R-008).
Each regular file may contain at most 1 MiB (1,048,576 bytes).
Each must be a nonempty array of pairs with a unique nonblank string
ID and a 64-character lowercase hexadecimal SHA-256 digest. IDs compare
exactly, without normalization. Symlinks in either path are rejected.

| Exit | Meaning |
|---|---|
| 0 | Ordered entries match. All four fields are zero. |
| 1 | Entries differ. Read the summary on standard output. |
| 2 | Comparison unavailable. Standard error says `unverifiable`. No counts. |

For example, `added=1 removed=0 changed=1 reordered=0` means one new ID
and one different digest under an existing ID. The order flag is 1
only when the sequence of shared IDs changes. Inserting an item at
the front alone leaves it zero. A renamed ID counts as removal and
addition. Formatting differences in JSON alone do not count.

The standalone tool reads the two files locally. Keep even the counts
private because they can reveal small-group activity. Shell history and
process listings may expose command arguments. Use neutral filenames.
Preserve an independent trusted reference. Matching inventories cannot
establish authorization, origin, consent, authenticity or completeness.
Do not use changing or hostile storage. The checks cannot eliminate
time-of-check/time-of-use races or provide a simultaneous snapshot.
