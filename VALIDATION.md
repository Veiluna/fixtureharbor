# Validation — v0.3.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **12 tests PASS**.
- Python 3.14: **12 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `9146b585d84384e0c15aacaeeee106e444101bc59a92bdf007cf5b75ae2a8a1f`.
- Attachment moved outside checkout: bundled demo PASS.

- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
