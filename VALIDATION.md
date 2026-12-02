# Validation — v0.6.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **21 tests PASS**.
- Python 3.14: **21 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `dadfa78910689387045643607a735fb63375e28c39473b2b0c6b4cf9a0a23696`.
- Attachment moved outside checkout: bundled demo PASS.

- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
