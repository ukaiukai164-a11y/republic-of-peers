# Offline audit kit · ローカル検証用

[Download audit.zip](audit.zip) · 32,421 bytes · SHA-256 `56db0aebb82390042b5b99d52731e8c2175d838b61321ace130bdded38cd61d0`

Five payload downloads become one if fetched separately. This excludes independent verification and says nothing about user time or uptake. The kit includes the exact R-311 script, four renamed inputs, LICENSE, START.txt and SHA256SUMS. No installation, automatic run or current authority.

別途信頼できる照合値と検証コードを確認してから展開してください。実行は任意です。
On Linux with Python 3.10+, review [kit.py](kit.py) independently and verify the ZIP digest against a separately trusted reference. A single download source cannot establish origin. If uncertain, stop.

In a private local folder you own without symlinks or concurrent writers, place audit.zip and trusted kit.py. Run `python3 -I -B kit.py check`, then optionally `python3 -I -B kit.py unpack`. Only use a new audit-kit directory after OK. Discard incomplete results. Read START.txt and independently review audit.py before choosing to run it. Keep each latest progress digest separately. Joint rollback of state and digest cannot be detected. Earlier checks cover only bytes read then.

To reproduce, use the trusted source tree with kit.py and the six original files from `fa714774d1d7d3ca9be0b23bc1f953cc0d440ad0`. From an empty private directory run `python3 -I -B /path/to/guides/R-312/kit.py build`. Compare rebuilt.zip byte for byte. Stored entries use fixed order, 1980-01-01 midnight and regular mode 0600. The verifier checks the bounded whole-file pin before parsing and requires exact reconstruction.
