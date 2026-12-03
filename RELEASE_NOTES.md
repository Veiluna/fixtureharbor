# v1.19.0 — Observed synthetic coverage gaps

新增：实测合成用例覆盖差集。本版新增独立分析 `case-coverage`，保留此前所有命令与分析。

New behavior: Observed synthetic coverage gaps. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (113 / 113 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `6c3ebe8b7227f7443959430f339d60d8469cf955083d74afb0cbf4c1fdecafa4`. Independent review required before publication.
