# v1.11.0 — Structural state edges

新增：结构状态边。本版新增独立分析 `transitions`，保留此前所有命令与分析。

New behavior: Structural state edges. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (95 / 95 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `c3e6f784151e574ebaa7fe27d9e452c4f350126cbe4b2929d4f3c603ceab4484`. Independent review required before publication.
