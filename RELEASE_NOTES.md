# v1.1.0 — Route catalogue

新增：路由目录。本版新增独立分析 `routes`，保留此前所有命令与分析。

New behavior: Route catalogue. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (75 / 75 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `96d1cc12d3a9ed23f337a87b9f1392ac12a89b11628bd2e0c63c6b08cf596376`. Independent review required before publication.
