# Validation — v0.4.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **13 tests PASS**.
- Python 3.14: **13 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `e3c5c0c84fcb772b3c6bc5b7e027df5d72f823eba3cd9e456cd94e0d4a5de100`.
- Attachment moved outside checkout: bundled demo PASS.

- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
