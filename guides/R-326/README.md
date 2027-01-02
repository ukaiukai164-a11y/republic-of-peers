# One public tree offline / 公開ソース全体の照合

信頼できる別経路で検証コードと下記の照合値を確認し、手元の通常ファイルを指定してください。ZIP は展開・実行しません。対象は固定版だけです。

Trust the verifier and confirm the final argument independently before use. In a trusted local directory with Python 3, run

    python3 -I -B verify.py source.zip de88979d5a8f96af62ead6d4d27b21d02f98e7c86a1bd8721f23c48c6b085968
    python3 -I -B check.py source.zip

The second command tests synthetic mutations. Only preparation needs a trusted Git repository

    git archive --format=zip 7d92ab68d73c2c119d2087dfefc863af4f2f317e > source.zip

Only the observed unprefixed 35739-byte ZIP (SHA256 0101db06b92ab7624a9e9e45bca630401aab59707ce63176492432bb9c6b9a6e) reaches parsing. Recompression, other Git versions or forge downloads may fail even with identical sources. Never extract based on this verdict.

The independent SHA256 manifest uses git ls-tree -rz and git cat-file blob on the pinned commit. Sort files by raw UTF-8 path bytes. Each row is mode, space, lowercase SHA256 of exact blob bytes, space, path, LF. All 21 modes are 100644 by Git reference. DOS attributes 0 and 16 distinguish files and directories only. Executability cannot be inferred from ZIP. Paths here are ASCII. Git tree ordering compares directory names with a trailing slash. Expected tree ad649e59ab8acb7e35223c7959273e02d027ebf6.

R312 checks four selected files. Here all 73289 source bytes are checked without installing Git on the receiving side. No history, authorship, current status, delivery or code safety proof.
