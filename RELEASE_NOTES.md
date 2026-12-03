# v1.18.0 — Synthetic case call inventory

新增：合成用例调用目录。本版新增独立分析 `case-routes`，保留此前所有命令与分析。

New behavior: Synthetic case call inventory. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (110 / 110 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `edf93caf775af37e22772c8e2a49605cf81eb71813ff12988ea134d326627e62`. Independent review required before publication.
