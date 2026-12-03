# v1.8.0 — Multiple-rule route clusters

新增：多规则路由簇。本版新增独立分析 `route-clusters`，保留此前所有命令与分析。

New behavior: Multiple-rule route clusters. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (89 / 89 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `13184f112af07d88d578420d74e7277e88668efab72588e4471a83ce64399934`. Independent review required before publication.
