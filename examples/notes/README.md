# Take your notes with you

**Public draft · fictional notes only.** Can you tell if an objection disappears after you leave a group? Once you have this repository and Python 3.10+, every step runs offline without membership or an account. Use Bash on Linux with standard shell utilities and a trusted local filesystem supporting hard links. Phones are untested.

Keep your own inventory. If the provider replaces both the notes and the inventory, they can agree even when dissent is missing. Separate folders below model independent storage on one machine.

### 1. Read the three notes and try refusing

Start at the repository root. Run each block in the same terminal. Stop on unexpected results.

```bash
reader=$(mktemp -d) && echo "$reader"
sample=examples/notes/reviewed.json
cat "$sample"
sha256sum "$sample"
```

Look for D, the objection to requiring real names. Confirm the whole-file digest printed above matches the value below. A changed newline also changes the digest. Stop if it differs. Review content and permissions yourself. A digest cannot establish consent.

```bash
reviewed=6ae890d706228d695366be46fff2e9c3f9f4f568128fce06f0bb9f129270014e
if python3 -I tools/copy_approved.py "$sample" "$reader/notes.json" --refuse "$reviewed"
then echo "Unexpected success"
else test ! -e "$reader/notes.json" && echo "No copy created"
fi
```

Expect an approval error and `No copy created`. You can stop here.

### 2. Keep a reference and approve this sample

If you choose to continue, save the ordered IDs and body digests first. Use the whole-file digest for approval only.

```bash
python3 -I tools/make_inventory.py "$sample" > "$reader/inventory.json" &&
python3 -I tools/copy_approved.py "$sample" "$reader/notes.json" --approve "$reviewed" &&
cmp "$sample" "$reader/notes.json" && echo "Exact copy"
```

### 3. Check the copy away from the provider

After `Exact copy`, switch to your own folder. Only the existing local checker, your inventory and the copy are needed. Remove D from a separate file to simulate an omission.

```bash
checker="$PWD/tools/check_export.py"
cd "$reader" || exit 1
python3 -I "$checker" inventory.json notes.json
echo "Exit $?"
sed '/"D"/d' notes.json > missing.json
python3 -I "$checker" inventory.json missing.json
echo "Exit $?"
```

Expect `match` (0), then `mismatch` (1). Exit 2 means the checker could not compare the files.

### 4. Make your own edition

```bash
sed 's/Reconsider the proposal./Discuss alternatives./' notes.json > edited.json
cat edited.json
python3 -I "$checker" inventory.json notes.json
echo "$reviewed  notes.json" | sha256sum -c -
```

The edited version keeps D. The original still reports `match` and `OK`. You may edit this fictional example under the [repository license](../../LICENSE). A comparison only tells you how a copy relates to your reference. It cannot reconstruct edit history, decide permission or explain why something changed.
