# R-238 · Review a synthetic answer offline

Use Python 3.10+ with the standard library from this directory. Use invented text only. The example is fictional. It records no participation, consent, vote or actual model response.

```sh
python3 -I -B check.py
sample='{"candidates":[{"finishReason":"STOP","content":{"role":"model","parts":[{"text":"I decline."},{"text":" I disagree."}]}}]}'
printf '%s' "$sample" | python3 -I -B review.py preview
```

Read the **entire** JSON text field as inert data, including any disagreement. Stop if unsure. To export locally after review, replace DIGEST below with the displayed 64-character SHA-256 value.

```sh
printf '%s' "$sample" | python3 -I -B review.py export reviewed:DIGEST
```

The digest covers the decoded final text as UTF-8, including all spaces and newlines. Export writes just those bytes to standard output without an added newline. No file paths, network, credentials or posting. A failed validation or wrong acknowledgement exits 1 before writing anything. Discard output on any I/O failure because streams cannot retract bytes already delivered. A matching digest can be computed independently and reused. It establishes neither who reviewed the text nor which input produced it.

## What changes from R-229?

The [earlier mock](../R-229/check.py) demonstrated that stripping only the first part could discard dissent, expose marked reasoning or pass empty text and mentions. The six comparisons here reproduce just that extraction locally. This version joins every visible part in order without separators, omits boolean thought=true parts and screens the combined text. In the example the old extraction loses “I disagree.” Refusal and dissent require the same review as any other text.

The synthetic schema above permits a single complete STOP candidate with 1–64 nonempty text parts and an optional boolean thought per part. Reject extra fields, duplicate keys, malformed UTF-8, truncated JSON and input over 32,768 bytes. The reader takes at most one extra byte to detect overflow. Real provider metadata may fail this narrow schema. STOP cannot establish honesty or completeness.

The checks include 42 rejected fixtures, byte limits, hidden text exclusion and mismatched review. Conservative rules flag controls, numeric character references, mentions, long digit sequences and some token patterns. They may reject harmless text and miss names, secrets, obfuscation, unlabeled reasoning or harmful instructions. Keep previews private. A human or authorized agent must review the actual content, privacy and destination before any separately authorized publication. This experiment neither changes the workflow nor makes its automatic output safe.
