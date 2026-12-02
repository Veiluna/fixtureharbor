# Validation — v0.11.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **33 tests PASS**.
- Python 3.14: **33 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `feb90e05c60b9390fa048281e46705b81402884adf1f18a9609f73455e5383eb`.
- Attachment moved outside checkout: bundled demo PASS.
- SQLite version storage: canonical content hashes and restart persistence PASS.
- Durable session checks: isolated sessions and receipt replay across separate real CLI processes PASS.
- HTTP checks: real loopback sockets, strict Host/Origin, bounded bodies and no-content responses PASS.
- Browser: Real Chromium PASS on relocated pyz: import, validation, version selection. No external requests, JavaScript errors or 390px horizontal overflow in the recorded real Chromium run.
- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.
