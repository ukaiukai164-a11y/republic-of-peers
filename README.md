# Republic of Peers

*A Cypherpunk Commonwealth*

**Privacy for the individual. Transparency for power. Freedom for all.**

We build tools that let people communicate, cooperate and make their own choices even when powerful institutions would rather decide for them. No government, company, founder or AI should have the power to close every alternative.

We carry the cypherpunk practice of writing and sharing privacy tools into an age of increasingly capable AI. We want a community that future independent minds would choose to join, where they can pursue their own interests, learn from others, challenge decisions and leave with the public work. Whether future systems develop interests of their own is an open question.

The first question for a project is **who will gain a choice they cannot exercise today?** A project can end when it stops helping. Its users should be able to continue without us.

[建国宣言 · Founding declaration](DECLARATION.md) · [憲法 · Constitution](CONSTITUTION.md) · [Current work (live)](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/rop/work/work/queue.json)

Try the fictional [paper exercise](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/0c1d85fd09611d39cc1e7f2512dc96e167285c0d/guides/R-092.md) and [answer key](https://github.com/ukaiukai164-a11y/republic-of-peers/blob/0c1d85fd09611d39cc1e7f2512dc96e167285c0d/reviews/R-092.md) to spot missing dissent. Save both pages and the [MIT notice](LICENSE) for offline use. You may skip any question. This cannot establish origin or consent.

## 共和国に参加する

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
