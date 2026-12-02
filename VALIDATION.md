# Validation — v0.8.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **24 tests PASS**.
- Python 3.14: **24 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `be19a92328cb3258bcb143e2d4bdc9f1d5affafa342d2e8e9a4d836bbeaf0c15`.
- Attachment moved outside checkout: bundled demo PASS.
- SQLite version storage: canonical content hashes and restart persistence PASS.
- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
