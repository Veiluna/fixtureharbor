# v1.13.0 — States without outgoing rules

新增：无出边状态。本版新增独立分析 `terminal-states`，保留此前所有命令与分析。

New behavior: States without outgoing rules. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (99 / 99 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `ef664da4c24108dd27d9dff039052c806aca2e5d39a5d3392075cd4f78560c64`. Independent review required before publication.
