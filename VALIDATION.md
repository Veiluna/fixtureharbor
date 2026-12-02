# Validation — v0.2.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **11 tests PASS**.
- Python 3.14: **11 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `143d8bb12de3cf43d7e29ac3c2f5ad3546315f43a46ef11a5f5df64407f2a5cd`.
- Attachment moved outside checkout: bundled demo PASS.

- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
