# v1.16.0 — Available routes by state

新增：按状态列出可用路由。本版新增独立分析 `state-routes`，保留此前所有命令与分析。

New behavior: Available routes by state. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (105 / 105 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `4ba49868ec7b2062283bd41d304c2277203bbe9baddbf7d2ad714f73c8aa3449`. Independent review required before publication.
