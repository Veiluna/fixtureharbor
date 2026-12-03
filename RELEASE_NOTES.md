# v1.20.0 — Synthetic scenario handoff

新增：合成场景交接摘要。本版新增独立分析 `handoff`，保留此前所有命令与分析。

New behavior: Synthetic scenario handoff. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (115 / 115 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `24a461b50a4107a0ffd9fafd5b90530567177bac5cce676d1e4d422bec8e95bc`. Independent review required before publication.
