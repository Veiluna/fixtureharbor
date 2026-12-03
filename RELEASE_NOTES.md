# v1.4.0 — Request constraint inventory

新增：请求约束目录。本版新增独立分析 `constraints`，保留此前所有命令与分析。

New behavior: Request constraint inventory. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (81 / 81 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `9aaaf97d91624e917ef5f4e83cc0482bc423ef6a8cd7ba9363f7a072fc2577a5`. Independent review required before publication.
