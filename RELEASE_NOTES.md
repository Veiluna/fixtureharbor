# v1.5.0 — Required header names

新增：必需 header 名称。本版新增独立分析 `headers`，保留此前所有命令与分析。

New behavior: Required header names. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (83 / 83 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `da9e18d9b081704eb42ba9e079a8721714c0dec2a17162d43c4c574ec904c1e5`. Independent review required before publication.
