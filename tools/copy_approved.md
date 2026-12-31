# Copy an approved snapshot offline

Use Python 3.10+ and small local files in directories you control. Prepare a nonempty UTF-8 JSON array of unique, nonblank public string IDs paired with string bodies, as in [make_inventory](make_inventory.md).

1. Review a stable candidate yourself. Inspect decoded IDs and bodies, including objections, for sensitive information. Establish permission to disclose third-party information separately. Refuse by withholding approval.
2. Independently confirm and retain the SHA-256 of the exact reviewed file, including whitespace and line endings. For example, use `sha256sum candidate.json` on Linux on that stable copy. Never automatically substitute a fresh digest from an unreviewed candidate. This digest covers the entire file, unlike the individual body digests in an inventory.
3. Only if you approve, replace the placeholder below with the retained 64 lowercase hexadecimal digits. Choose a new destination.

```sh
python3 -I tools/copy_approved.py candidate.json copy.json --approve REVIEWED_SHA256
```

Exit 0 means the CLI validated and copied the same in-memory snapshot. Compare the copy with an independently saved inventory using [check_export](check_export.md). Approval is a caller instruction. The tool cannot authenticate the reviewer, detect private information, infer consent or publish anything.

Missing approval, digest mismatch and malformed input fail before opening the destination. Exclusive binary creation relies on local filesystem support and refuses existing paths. Permissions depend on the OS and umask. Use trusted directories without concurrent changes. Writes are visible before completion. Interruption or disk errors can leave an empty or partial new file. After failure, inspect the destination before retrying with a fresh name. No crash durability is guaranteed.

Run `python3 -I -m unittest discover -s tests -p test_copy_approved.py` for synthetic CLI tests.
