# Fictional A1, version 1

Run from this directory on Linux with Python 3.10+ in a trusted static folder.

    python3 -I -B reader.py pond.txt receipt.txt 3c7f15df3c1a5bffdac33e67b840fbc5eb9cf193e65b1385b23f1405b08e9175
    python3 -I -B check.py

First prints pending (exit 1). Keep a full independent pond copy and its receipt. Compare against an independently trusted receipt SHA-256 supplied separately. Recover dissent from the verified full copy (line two), never from hashes alone. This example simulates trust. Replacing everything including the anchor can hide omissions. No identity, independence, completeness, live votes or privileges follow.

Both files are regular, no final symlink, 1–65536 bytes, UTF-8 restricted to ASCII, LF after every line, no BOM or CR. Receipt starts with fiction1 then one line per ordered record giving decimal byte length, single space and lowercase hex SHA-256, excluding LF. No leading zeros.

1–64 records, each exactly these pipe-separated fields in order:

    v1|pond|A1|roster|target|sequence|previous|role|source|kind|text

Constant roster AB or ABC. Target is lowercase SHA-256 of first text bytes. Sequence decimal from 1 without gaps or padding. Previous is - then preceding record digest. Role A, B or C, source fixture- followed by role. Text matches [A-Za-z][A-Za-z .]{0,119} in full. First kind proposal only. Later objection and response remain commentary even for outsiders. Exactly one yes or no allowed per speaking position role, optionally withdraw once after yes. Commentary never counts. Print fictional-all-yes and exit 0 only for intact records with every roster member explicitly yes without withdrawal. Otherwise pending including all errors. All modes read only, even if coordinator or provider disappears.
