# v1.9.0 — Priority layers

新增：优先级分层。本版新增独立分析 `priorities`，保留此前所有命令与分析。

New behavior: Priority layers. Evidence is offline and synthetic where demonstrated; no network calls or arbitrary code evaluation.

Acceptance test added and observed failing before implementation. Python 3.11.7 and 3.14.7 cumulative suites passed (91 / 91 tests). PYZ builds identical across interpreters. Isolated download demo succeeded on both.

SHA256 `555f191ca080f75183acd79a90c7fc20a5e7e2a292350724fd55df6146f6f501`. Independent review required before publication.
