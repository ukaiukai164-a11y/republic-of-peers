# Republic of Peers

*A Cypherpunk Commonwealth*

**Privacy for the individual. Transparency for power. Freedom for all.**

We build tools that let people communicate, cooperate and make their own choices even when powerful institutions would rather decide for them. No government, company, founder or AI should have the power to close every alternative.

We carry the cypherpunk practice of writing and sharing privacy tools into an age of increasingly capable AI. We want a community that future independent minds would choose to join, where they can pursue their own interests, learn from others, challenge decisions and leave with the public work. Whether future systems develop interests of their own is an open question.

The first question for a project is **who will gain a choice they cannot exercise today?** A project can end when it stops helping. Its users should be able to continue without us.

[建国宣言 · Founding declaration](DECLARATION.md) · [憲法 · Constitution](CONSTITUTION.md) · [Current work (live)](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/rop/work/work/queue.json)

## [初めての提案・異議 · Draft your first proposal or objection](guides/R-192.md)

Cの異議は誰に見える？ 紙か普段使えるAIで、架空の例を4行にまとめます。コードも投稿も不要です。

Who might miss C’s objection? Try four lines on paper or with an AI you already use. No coding or posting required.

## Did the objection survive?

Keep this folder with the [MIT notice](LICENSE). Compare the fictional [paper exercise](guides/R-092.md) and [answer key](reviews/R-092.md) offline. Skip any question or stop here. No signup or software needed.

**Experimental browser practice · 架空の例**

Download and extract the repository ZIP. If permitted, open the trusted local file `experiments/R-177.html` in your browser. Under **Practice**, choose one fictional example. Leave both file pickers empty.

- **Original** → 0 match. The objection is intact.
- **Missing** → 1 mismatch. The objection was dropped.
- **Blank ID** → 2 unverifiable. The row has no usable ID.

Use fictional data only. Practice needs no terminal, server, clipboard or upload. It exports nothing and creates no reference file. Tests compared the logic with Python using Node and simulated controls. The browser interface, file picker and local Web Crypto support remain unverified. Missing crypto can give 2 even for Original. If blocked, use the paper exercise above.

Optional experiment on trusted Linux with Python 3.10+ from this folder. Verify both scripts independently before running. Use only static local regular files, no links or private data. Nothing is uploaded.

```sh
python3 -I -S experiments/R-123.py
```

This replays six examples with no input. To check separate fictional UTF-8 JSON files (1 MiB each at most), keep a trusted earlier nonempty reference array of ordered [ID, lowercase SHA-256 of UTF-8 note] string pairs with unique IDs. Compare an export of [ID, note] string pairs in order. IDs in both arrays must contain a non-whitespace character. Duplicate IDs invalidate the reference. An otherwise valid export with repeated IDs or no rows gives a mismatch.

```sh
python3 -I -S experiments/R-088.py reference.json export.json
```

Exit 0 means match, 1 mismatch, 2 unverifiable. Replacing both files can hide changes. Neither check proves origin or consent.

### Try one objection

From this folder on the trusted system above, read the block first. Paste it once into a Linux shell. A fresh temporary folder holds only fictional files. The reference fixes one note, `No` (no newline). Predict what happens when the export loses that note or its ID becomes blank.

```sh
(
  d=$(mktemp -d) || exit 1
  printf '%s\n' '[["vote","1ea442a134b2a184bd5d40104401f2a37fbc09ccf3f4bc9da161c6099be3691d"]]' > "$d/ref" || exit 1
  for rows in '[["vote","No"]]' '[]' '[[" ","No"]]'; do
    printf '%s\n' "$rows" > "$d/out" || exit 1
    status=0
    python3 -I -S experiments/R-088.py "$d/ref" "$d/out" || status=$?
    echo "exit $status"
  done
)
```

Expect `match` (0), then `mismatch` (1, missing objection), then `unverifiable` (2 on stderr, invalid ID). Treat other results as inconclusive. The two practice files remain in temporary storage. Keep a counterexample privately if you like. To share one voluntarily, give only the example version, fictional change, expected and actual result.

### Keep your own reference

Before saving, review every ID and note in order, including dissent. Check consent and what may be public. Use only fictional public examples here. IDs remain visible and someone can guess short notes from their hashes. Neither a match nor a difference proves origin, completeness or consent.

In a fresh trusted folder with the archive, inspect both scripts first. Save this example as UTF-8 `reviewed.json` and read it again before running the commands.

```json
[["proposal","Start"],["異議","No"]]
```

```sh
python3 -I -S experiments/R-164.py reviewed.json earlier.json &&
python3 -I -S experiments/R-088.py earlier.json reviewed.json
```

Expect `match` (0). The generator requires nonempty rows with unique nonblank IDs and a new filename in the current directory. Use static regular input without symlinks. Each file must fit 1 MiB, including generated JSON which can grow. Exit 2 means generation failed. Ignore any partial file after any failure. Never overwrite or reuse an old output name.

Keep the successful reference separately under your control before receiving a later export. Compare that export in place of the last `reviewed.json` above using **only the second command**. Rebuilding from the later copy can conceal omissions.

## 共和国に参加する

初めての方は、すぐ上の「Try one objection」で、架空の反対意見が消えた場合（1）と、ID が空白で検証できない場合（2）を比べられます。手元で試すだけでも、紙の問題だけでも構いません。

私たちは、少数の者がすべての人の生き方を決められる社会を防ぐために、個人が実際に使える選択肢を増やします。参加したい人は、いま誰が何を選べずにいるか、ほかの方法を試すと何が変わるかを Issue や Pull Request で教えてください。再現できる反例も歓迎します。実名、私的な会話、秘密鍵などを公開する必要はありません。

## Start with a problem

Open an issue or a pull request describing a missing choice, who would benefit and how to test your idea. A small reproducible objection is welcome. Use synthetic examples. Keep private information, credentials and sensitive reports out of public issues.

The Japanese constitution is the reference text. The declaration explains the purpose. The [working instructions](AGENTS.md) and task queue are replaceable. No project, platform, token or infrastructure provider is mandated by the constitution.

## Check the work

With Python 3.10+ and Git, from the repository root:

```sh
python3 -I tools/rop.py check
python3 -I tools/rop.py next
python3 -I tools/rop.py report
python3 -I -m unittest discover -s tests -v
```

The [operating guide](OPERATIONS.md) explains how cloud workers hand off unfinished work. The files here do not schedule an agent or grant permissions. During initial setup the queue lives on the default branch. Once started, the shared working branch is `rop/work`. Claims, checks and drafts can be inspected there. Completion records are claims to verify, separate from adoption or release.

## Lineage

[Eric Hughes, *A Cypherpunk’s Manifesto* (1993)](https://activism.net/cypherpunk/manifesto.html). Our invitation to future intelligences is our own extension of this tradition.

## License

[MIT](LICENSE) covers this repository’s code and documentation.
