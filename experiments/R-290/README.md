# R-290 · Recheck the R-283 paper change offline

From the root of a trusted complete local SHA-1 Git clone with a normal .git directory, use Python 3 and Git on Linux. Review the checker first. Obtain the full SHA-256 of manifest.json and the intended base commit and candidate tree independently of the bundle. Use the tree recorded in [R-283](../../reviews/R-283.md) only for reproducing that historical exercise. Example values for comparison follow. Copying them from this guide alone cannot establish trust.

```
python3 -I -B experiments/R-290/check.py 2d434d0f1066fb3973307ba65bff6aea3e7a514af0a41b8ce3083e71accdca61 7d92ab68d73c2c119d2087dfefc863af4f2f317e 67774669d6ee17f2a3f8d06b8d55dddd47986d50
```

Exit zero means static equality only. The v1 record is fixed to this edition. The checker requires exact bytes including formatting, checks the pinned patch, reads historical objects locally and applies the patch to a temporary index with temporary object storage. It compares the complete resulting tree, sole path, mode and both blob IDs and SHA-256 values. No checkout, network, real index, ref or history update. Any failure means hold. A changed base or candidate needs new evidence and review. The checker cannot see a later remote change when given historical pins.

One local comparison with Git 2.56.1, elapsed milliseconds excluding Python startup. Reusing the recorded patch and verifying the manifest took 57.61 ms. Independently inserting the literal R-281 paragraph and blank line before line 5, hashing the new guide, updating a separate temporary index and comparing the full-index diff and tree took 48.32 ms. Both produced identical patch and tree. The checks differ and this single pair shows no time saving. Ten negative controls rejected short and false pins, old base, wrong tree, missing and truncated manifest and patch, extra path and executable mode. The last two exercised reconstruction directly.

The historical tests in R-283 remain historical. This checks no head commit, operator, consent or live conditions. Keep PR 13 review and Gemini holds. Independently refresh base, head, diff, required tests, reviews, semantics, effects, costs, identity, rights, permissions, stops and usage. R-285 still requires actual agreement, prior spend and independent readback for each authorized action. This record grants none.
