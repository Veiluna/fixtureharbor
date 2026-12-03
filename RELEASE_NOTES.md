# v1.14.0 — Noninitial states without incoming edges

新增：无入边非初始状态。本版新增独立分析 `no-incoming`，保留此前所有命令与分析。

New behavior: Noninitial states without incoming edges. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (101 / 101 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `19d8c8b13ad66d5f8b3e6d70bbeb667cb7c2d4ba12af1d909e9abf9bf8da6c8a`. Independent review required before publication.
