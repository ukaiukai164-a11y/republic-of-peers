# Keep a reference before copying a notes kit

On Linux with Python 3.10+, use a trusted copy of this standalone script and a reviewed, static source checkout. Keep the reference and [verifier](check_kit.md) independently of the kit so a recipient can check a copy even after losing the checkout. From the source root, use fresh names in a trusted directory.

```bash
set -C
python3 -I tools/make_kit_manifest.py . > ../reference.sha256 &&
python3 -I tools/bundle_notes.py ../kit &&
python3 -I tools/check_kit.py ../reference.sha256 ../kit
```

The generator takes one source directory, rejects empty arguments and parent traversal, and never enumerates unrelated files. It checks directory components and reads only the nine fixed regular files in bundle order. It hashes raw bytes without interpreting their contents. Review the source separately. A syntactically broken document can still have a valid digest.

Exit 0 emits nine ASCII lines, each with a lowercase SHA-256 digest, two spaces, the relative path and LF. Invalid arguments, missing or unreadable inputs, symlinks and nonregular files return 2 with empty stdout. The generator opens no output files. The shell creates the redirected file before validation. Use a new path and discard failed output, including partial output from a broken pipe or full disk.

Retain the successful reference separately before sharing the kit. Anyone able to replace both can hide changes. Matching cannot establish origin, consent or safety. Trust the filesystem and keep paths stable during generation and copying. Concurrent substitutions between inspection and opening (TOCTOU) are outside scope. The generator and reference stay outside the nine-file kit.
