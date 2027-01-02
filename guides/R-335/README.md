# 公開前の確認 / Review one draft

信頼できる index.html をオフラインで開き、修正後の文を貼り付けるかファイルを選びます。必要に応じて「指定語句」「編集前と比較」を選び、確認します。変更行には削除した内容も出ます。消去してタブを閉じます。

Verify the HTML independently and open offline without extensions or sync. Enter the revision once. Enable either or both options before Scan. For all three checks this replaces three separate revision selections with one. One revision read per successful file scan. Disabled fields are ignored but visible until cleared. Any invalid enabled input stops the whole report.

- R318 searches the revision for ASCII email shapes, HTTP(S) userinfo, key headers and selected credential markers. Counts may overlap. Variants can be missed and examples can match.
- R334 counts exact overlapping substrings in the revision, one term per line. No blank lines or trailing newline. Case, whitespace and Unicode forms matter.
- R333 compares up to 500 lines per draft, CRLF treated as LF, lone CR refused, final LF significant. Longest common subsequence, deletion first on ties. Reveal shows changed lines only, with source numbers. Hide conceals them again.

Each input file or pasted draft ≤65,536 UTF-8 bytes. Browser paste may convert line endings. Reject NUL and invalid encoding. Preserve file BOM for literal and diff fidelity. As required for searches, the revision cannot be blank even when comparing. An empty original file is allowed.

Inputs, picker names and removed data may be visible. Clear cannot erase device history. No copying, sharing or edits to source files. Check consent and remaining sensitive material yourself. Run node check.cjs for synthetic simulated DOM tests. Native UI and actual use unverified.

## R-339 · 不可視文字 / Selected controls

修正後のみを集計します。原文の件数は含みません。表示順や字形が変わる場合があります。言語や絵文字に必要な文字もあり、検出は悪意や秘密の判定には使えません。

Each occurrence in the unmodified revision contributes one count to its group.

- Bidi uses U+061C, U+200E–200F, U+202A–202E and U+2066–2069.
- Zero-width covers U+200B–200D and U+2060. A joined emoji can contribute a joiner.
- FEFF counts U+FEFF anywhere, including a leading UTF-8 BOM retained from a file.

Inserting U+200B between “pass” and “word” in the fictional marker “password:fiction” changes both marker and exact “password” hits from one to zero. The zero-width count rises to one. No text is stripped or normalized for these searches. Counts cannot determine intent or detect every disguise. Either draft may look misleading on reveal, even with zero counts for the revision.

Original R-335 edition at commit `a0e5ea5015220a0ba7aa719a8369b018248df48d`.
