# Validation — v0.9.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **26 tests PASS**.
- Python 3.14: **26 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `2225b7f4394fb73b9a8fc3b7d6ac2f8b0c1104ab1ffa82348e69984925cd89c1`.
- Attachment moved outside checkout: bundled demo PASS.
- SQLite version storage: canonical content hashes and restart persistence PASS.
- Durable session checks: isolated sessions and receipt replay across separate real CLI processes PASS.
- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
