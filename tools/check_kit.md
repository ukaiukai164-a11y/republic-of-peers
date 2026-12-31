# Check an offline R-012 kit

Keep a trusted copy of check_kit.py and a separate reference outside the kit. On Linux with Python 3.10+, run the following from a trusted source before bundling. Use a fresh reference name and retain it independently.

```bash
set -C
sha256sum LICENSE examples/notes/{README.md,reviewed.json} tools/{check_export,copy_approved,make_inventory}.{py,md} > ../reference.sha256 &&
python3 -I tools/bundle_notes.py ../kit &&
python3 -I tools/check_kit.py ../reference.sha256 ../kit
```

Only the last command performs verification. It works offline without the source checkout and writes no files. The regular ASCII reference must contain exactly the nine paths above, once each in any order. Each line is 64 lowercase SHA-256 hex digits over the file bytes, two spaces, the exact relative path and LF. No blank lines or links.

- 0 means the nine regular files match and only expected directories exist.
- 1 means invalid or unreadable kit, including symlinks. Avoid using it and retry into a fresh directory.
- 2 means invalid arguments or unreadable or invalid reference. The verifier checks the reference first. Recover it from trusted storage.

Use static trusted directories. Concurrent replacements between checks and reads (TOCTOU) and hostile filesystems are outside scope. Replacing both manifest and kit can conceal changes. A match cannot prove origin, consent or safety.
