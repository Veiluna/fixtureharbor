# v1.15.0 — Rule-state availability matrix

新增：规则状态可用矩阵。本版新增独立分析 `state-matrix`，保留此前所有命令与分析。

New behavior: Rule-state availability matrix. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (103 / 103 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `c48e8eecbe54da252789cb62105fd3e3985052bb3d4391a77ed5e9790df85979`. Independent review required before publication.
