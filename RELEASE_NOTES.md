# v1.10.0 — Same-route priority candidates

新增：同路由同优先级候选。本版新增独立分析 `tie-candidates`，保留此前所有命令与分析。

New behavior: Same-route priority candidates. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (93 / 93 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `817ae314a8c834320790837bf83d0a2388aa4d7f82b9ac948cd56e86811290f3`. Independent review required before publication.
