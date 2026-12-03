# v1.12.0 — Structurally reachable states

新增：结构可达状态。本版新增独立分析 `reachable`，保留此前所有命令与分析。

New behavior: Structurally reachable states. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (97 / 97 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `1b62c410980c2684c3d23892571b0f8e0ec931bcc6e80adbc094824045c0930e`. Independent review required before publication.
