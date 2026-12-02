# Validation — v0.10.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **29 tests PASS**.
- Python 3.14: **29 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `5833c32e75ef62306f8c9a19db0c96c044847dddac812827f4fb2823acb57355`.
- Attachment moved outside checkout: bundled demo PASS.
- SQLite version storage: canonical content hashes and restart persistence PASS.
- Durable session checks: isolated sessions and receipt replay across separate real CLI processes PASS.
- HTTP checks: real loopback sockets, strict Host/Origin, bounded bodies and no-content responses PASS.
- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
