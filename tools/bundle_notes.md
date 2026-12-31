# Keep the offline notes kit

From a trusted, stable checkout on Linux with Python 3.10+, choose a new directory outside the checkout under a parent you control.

```sh
python3 -I tools/bundle_notes.py ../notes-kit
```

On exit 0, start in the new folder and follow [the walkthrough](../examples/notes/README.md) at `examples/notes/README.md`. Treat the kit root as the repository root. The three CLI guides refer to developer tests that remain in the original repository. The kit contains exactly those three guides, their three Python tools, the walkthrough, the fictional JSON and LICENSE. It needs no Git connection or provider.

Existing destinations and linked or nonregular sources are refused. A failed copy can leave an incomplete new folder. Use a fresh name to retry. Keep both paths free from concurrent modification. The allowlist selects paths only. It cannot authenticate a checkout, verify signatures, find sensitive information in a permitted file or establish consent. Review the source independently. No external distribution occurs.

Run `python3 -I -m unittest discover -s tests -p test_bundle_notes.py` in the original checkout. The test discards its temporary source tree before exercising the kit. The intact sample matched (0) and removing the objection produced a mismatch (1).
