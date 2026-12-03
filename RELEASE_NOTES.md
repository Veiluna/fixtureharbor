# v1.7.0 — Body constraint types

新增：body 约束类型。本版新增独立分析 `body-types`，保留此前所有命令与分析。

New behavior: Body constraint types. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (87 / 87 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `a61812b1e777f19db46d2ada6cc0ca51c78fa6e586175f0054f2770aaf52655d`. Independent review required before publication.
