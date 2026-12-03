# v1.2.0 — Method distribution

新增：方法分布。本版新增独立分析 `methods`，保留此前所有命令与分析。

New behavior: Method distribution. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (77 / 77 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `d6a3e959d0676acdd36bf6590247e4e719adeebf7927f572648c52373fa9be49`. Independent review required before publication.
