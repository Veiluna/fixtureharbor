# v1.6.0 — Query parameter names

新增：query 参数名称。本版新增独立分析 `query-keys`，保留此前所有命令与分析。

New behavior: Query parameter names. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (85 / 85 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `6961f091a4d94c6eb0e6dc2b816f2747832d61da850e6ff61b73585c415553b3`. Independent review required before publication.
