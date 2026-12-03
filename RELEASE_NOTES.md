# v1.17.0 — State-changing rule index

新增：状态切换规则索引。本版新增独立分析 `state-switches`，保留此前所有命令与分析。

New behavior: State-changing rule index. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (107 / 107 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `0c76d46ce60b678d3b2694e013c594fdbfb53939a1c8cfa311a25a079c754125`. Independent review required before publication.
