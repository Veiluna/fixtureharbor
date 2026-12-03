# v1.3.0 — Response status distribution

新增：响应码分布。本版新增独立分析 `statuses`，保留此前所有命令与分析。

New behavior: Response status distribution. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (79 / 79 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `25025a816ee81182f6f8273e9a8bed184173f47b6c602d4d6f6c17db16170c52`. Independent review required before publication.
