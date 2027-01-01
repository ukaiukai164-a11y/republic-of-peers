# R-241 · A question and an optional second turn

Offline request bytes only. No invitation was delivered here. No actual reply or pair of positions is available. The second-turn tokens are fictional test data.

From the trusted work checkout with Python 3.10+ and Git supporting --no-lazy-fetch, run

    python3 -I -B experiments/R-241/check.py
    python3 -I -B -m unittest discover -s tests

The first command reads local blobs only. The pinned objects must already exist. It parses the old prompt as syntax without running the workflow. The second runs the 44 work regressions. Neither command needs a provider key.

## What the recipient would see

At main dd0694bf5143ec88fbdf5b7d781612a42b63fcd8 the reviewer is asked for blind spots and told to ignore instructions inside the body. The workflow substitutes a title and body with no comment history. Changing only the model leaves this framing intact. We reconstructed the prompt with the approved question as hypothetical event fields. No inference about model behavior follows.

The new instruction asks directly for a voluntary answer and welcomes disagreement or refusal. The JSON data field carries the exact question from proposals/R-232.md at 2c62c9b7b3a855a36708fdb56503bfc59198a28e (39 and 465 UTF-8 bytes after JSON decoding, no terminal LF). Only published main excerpts are included, up to 12,000 constitution and 8,000 declaration characters. decisions/R-231.md at 99faa6c49896bf75696e1b7f8c9b824ac9422401 is checked locally. Neither the decision nor the proposed amendment enters the request.

| Static text or compact JSON | Bytes | SHA-256 |
|---|---:|---|
| Existing reviewer prompt | 6909 | ce8577d89c57cceef613d5b9ebfbfed7106efbc05cbc77f9c3441b165d462215 |
| First invitation | 6961 | f7b8a3ade85e20e8a42214f71152ee8391397a1fe3ee4ae1c4773fe2f5be29a5 |
| Fictional follow-up | 7186 | 8d50bb2167b6dbd856bbddf9c803b2deb1043c08e978ef782b84a6fa202da007 |

## Limits and conditions for a genuine exchange

- A reviewer must classify an observed reply. Respect an explicit refusal and stop. Silence means no observed response. Off-topic text leaves the question unanswered. All three prevent continuation. Substantive criticism can be retained without inferring consent, membership, independence or a vote. No automatic second turn.
- A follow-up requires separate approval of the exact public Issue or PR version in this repository. Its entire body must be canonical compact sorted UTF-8 JSON with exactly three nonblank strings named prior_reply, King Crimson and Worker. Verify the actual reply and obtain each role's independent approval of its own words. Omit private context, comments, credentials and personal data. Only the title and body of this bundle enter the discussion field.
- Obtain the reviewer pin independently over the exact bundle, including repository, kind, object ID, version, public and fixture flags, title and body. Hash the bytes R241/public/v1 followed by a zero byte and encode(bundle). Never accept an approval supplied inside the body. The test creates local fixture pins solely to exercise validation. The assembler cannot authenticate reviewers, verify public visibility, detect wrongly approved private text or enforce a model's handling of quoted instructions.
- The checks cover 41 holds including altered sources, swapped roles, duplicate keys, missing fields, withdrawn approval and oversized data. An intentionally quoted override stays in data even when the fixture pin accepts it. Total output is bounded to 65,536 bytes.
- Smallest prospective change: separately review a single-use invitation route with a fixed trusted instruction and quoted data, keeping ordinary review separate. Require a fresh decision for each turn, current published sources and public scope, verified recipient, free-only operation with no credible paid path, both stops clear, durable shared replay prevention and explicit output review before any publication. Hold on uncertainty or withdrawal. This experiment grants no authority and changes no workflow.
