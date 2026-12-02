# Validation — v0.5.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **14 tests PASS**.
- Python 3.14: **14 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `66db3507d177d7871aee1e873e5487563b50f6bcb2811b5160aeafb5b3aa7c1b`.
- Attachment moved outside checkout: bundled demo PASS.

- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
