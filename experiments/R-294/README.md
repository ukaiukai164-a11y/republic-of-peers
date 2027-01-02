# R-294 · Offline answer review candidate

Run `python3 -I -B check.py` here with Python 3.10+ and synthetic inputs only. The check reproduces the first-part strip expression from main 7d92ab68d73c2c119d2087dfefc863af4f2f317e. It loses later text, can return a thought, accepts a blank and passes a mention. Only counts are printed.

## Private extraction

Following [GenerateContent](https://ai.google.dev/api/generate-content) and [thinking parts](https://ai.google.dev/gemini-api/docs/generate-content/thinking), extract accepts a conservative text-only subset. One model STOP, no prompt block or blocked rating. Usage metadata is an opaque object. Unknown part types and mixed tools hold. Boolean thought text and optional base64 signatures never enter the result. An authorized local reviewer receives exact visible UTF-8 bytes and SHA-256 in memory or None. No trimming or separators. Limits are 65536 input bytes, 128 parts and 8192 output bytes. LF is allowed. Normalization only aids screening. Obfuscation, misleading metadata, unsafe markup, private information and unmarked reasoning can evade heuristics. Review every byte as inert data privately, including refusal and dissent. Never log payloads, diagnostics or locals.

## No live route

R-238 exact review, R-239 prior spend and R-240 handoff are separate here. simulate compares fictional trusted pins to observed fields and fresh evidence at each phase. Event and run stand for the exact trigger and first job. The request digest covers already approved bytes only. No new discussion or diff. Publication needs a distinct binding to reviewed bytes and destination with fresh independent approval. Missing evidence holds. FIXTURE_ONLY grants nothing.

The comparison cannot authenticate observations, read either live stop, verify costs or consent, consume a shared marker or detect replay by itself. Repeating identical fictional inputs repeats the result. Keep actual calls blocked until every route shares verifiable atomic consumption, both stops and all live gates are checked immediately, and a confidential authenticated return exists (R-242/252/254/293). No automatic posting, retry, workflow integration or evidence of external participation.

## R-295 · Screening the assembled answer

The original f9c6f3281d82718ccd59cbcb48865299b8239240 missed split decimal, hexadecimal and nested entity mentions and two filler-only fixtures. Following R-238, check raw and NFKC forms at every layer. Hold all numeric references and ambiguous commat prefixes, nonprintable characters except LF, selected fillers and mark-only strings. Allow at most three HTML decoding passes to settle. Both extraction and synthetic publication check the same screen. Returned bytes and their hash always describe the original visible text.

HTTP links, runs of seven digits with common separators and long token-like strings may expose identifiers. They can also flag harmless dates or references. Test the 32-character token rule before whitespace removal so ordinary English sentences do not become one token. These heuristics miss some disguises and cannot certify privacy or rendering. Keep private review mandatory and never execute or send the output.
