# Validation — v0.12.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **35 tests PASS**.
- Python 3.14: **35 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `762a5efc8dbe48c0d8594a0434da2856af05f5025a55ec2953e34ac0f708dfbe`.
- Attachment moved outside checkout: bundled demo PASS.
- SQLite version storage: canonical content hashes and restart persistence PASS.
- Durable session checks: isolated sessions and receipt replay across separate real CLI processes PASS.
- HTTP checks: real loopback sockets, strict Host/Origin, bounded bodies and no-content responses PASS.
- Browser: Real Chromium PASS on relocated pyz: import, validation, version selection, step rehearsal and state evidence. No external requests, JavaScript errors or 390px horizontal overflow in the recorded real Chromium run.
- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
