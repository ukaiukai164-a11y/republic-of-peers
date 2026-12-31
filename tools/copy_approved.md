# Copy an approved snapshot offline

Use Python 3.10+ and small local files in directories you control. Prepare a nonempty UTF-8 JSON array of unique, nonblank public string IDs paired with string bodies, as in [make_inventory](make_inventory.md).

1. Review a stable candidate yourself. Inspect decoded IDs and bodies, including objections, for sensitive information. Establish permission to disclose third-party information separately. Refuse by withholding approval.
2. Independently confirm and retain the SHA-256 of the exact reviewed file, including whitespace and line endings. For example, use `sha256sum candidate.json` on Linux on that stable copy. Never automatically substitute a fresh digest from an unreviewed candidate. This digest covers the entire file, unlike the individual body digests in an inventory.
3. Only if you approve, replace the placeholder below with the retained 64 lowercase hexadecimal digits. Choose a new destination.

```sh
python3 -I tools/copy_approved.py candidate.json copy.json --approve REVIEWED_SHA256
```

Exit 0 means the CLI validated and copied the same in-memory snapshot. Compare the copy with an independently saved inventory using [check_export](check_export.md). Approval is a caller instruction. The tool cannot authenticate the reviewer, detect private information, infer consent or publish anything.

Missing approval, digest mismatch and malformed input fail before staging. Use a trusted local directory whose path and staging files cannot be replaced by other users. The CLI exclusively creates a temporary file there, writes the approved bytes and closes it. It then creates the final name atomically with a hard link. A pre-existing or competing entry wins. An unsupported link operation fails without a fallback that could overwrite data.

The CLI attempts to unlink the temporary name on success and ordinary errors. SIGKILL or a cleanup error can leave a partial or complete temporary file (prefix .rop- or _rop-). After linking, both names may refer to the same complete file. Check the destination before retrying and never edit a leftover staging file in place. Atomic visibility depends on local filesystem semantics. There is no file or directory sync and no guarantee of durability after power loss.

Synthetic tests ran on Linux with OverlayFS. They injected an exception after flushing four bytes, simulated unsupported hard links and created a competing destination immediately before the real link call. No partial final file appeared and the competing bytes survived. Power loss, SIGKILL and other operating systems were not exercised.

Run `python3 -I -m unittest discover -s tests -p test_copy_approved.py` for synthetic CLI tests.
