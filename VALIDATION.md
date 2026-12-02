# Validation — v1.0.0

- New increment acceptance failed before implementation, then cumulative baseline passed.
- Boundary acceptance failed before hardening, then cumulative regression passed.
- Python 3.11.17: **73 tests PASS**.
- Python 3.14: **73 tests PASS**.
- Ruff format check and Python AST parse: PASS for all source and tests.
- Reproducible build on Python 3.11 and 3.14: identical SHA256 `99f3111e1baedd19c5e633be4752e631647aa0af28d366166b3562fd8bedd2cb`.
- Attachment moved outside checkout: bundled demo PASS.
- SQLite version storage: canonical content hashes and restart persistence PASS.
- Durable session checks: isolated sessions and receipt replay across separate real CLI processes PASS.
- HTTP checks: real loopback sockets, strict Host/Origin, bounded bodies and no-content responses PASS.
- Browser: Real Chromium PASS on relocated pyz: import, validation, version selection, step rehearsal and state evidence, structural comparison, coverage, offline report and first-deviation trace; screenshot docs/workbench.png. No external requests, JavaScript errors or 390px horizontal overflow in the recorded real Chromium run.
- CLI artifact preflight: existing files, same-source outputs and aliases rejected; staged group rollback and XML 1.0 serialization PASS.
- Freeze: output size accepted by replay; exact SHA256-verified bundle copied with only the pyz to another directory and replayed PASS.
- Release tree and pyz contain no bytecode, local databases, generator tools, credentials or machine paths.

## Unicode and transaction regression checks

- Relocated zipapp on an ASCII-only console: Chinese and supplementary Unicode characters round-trip in JSON; invalid surrogate input produces a structured diagnostic.
- Native Python: scenario, request, matcher and canonical JSON reject surrogate strings and keys with Invalid. Valid scalar content retains its canonical UTF-8 bytes.
- SQLite rejects invalid Unicode in content and version IDs with Invalid before writing. Valid non-ASCII scenario hashes agree with the canonical UTF-8 SHA256.
- Atomic first use: missing key, unreadable request and ambiguous match leave the session ID available to another version. A successful retry replays the receipt across CLI processes.
- Real loopback HTTP: duplicate keys containing an unpaired surrogate return a JSON error. A later valid request receives the original Unicode response.
- Real Chromium: invalid surrogate imports show a diagnostic, and a subsequent Unicode scenario imports successfully.
- A valid Unicode case produces readable JUnit with CLI exit 0. Invalid surrogate input exits 2 before report creation.
- A Unicode case name survives actual HTML download in Chromium. Invalid report names receive a structured HTTP 400.
- Trace identified the first step when two initial states converged to the same final state with identical responses (CLI and real Chromium).
- Real HTTP depth boundary: standalone 127/128-level scenario, case and HTTP body inputs succeed. A 129-level document receives structured HTTP 400. Object and source-text cases agree. Workbench output wrappers and receipt replay preserve the full successful result.
- Real Chromium: the 127- and 128-level cases ran to completion with the complete expected response visible, and importing a 129-level scenario displayed a validation error.
- Strict native JSON: external consumers distinguish tuples from lists and require plain string object keys. Invalid types, non-finite numbers, cycles, and excessive nesting raise Invalid. Valid acyclic shared data keeps the established canonical bytes and SHA256.
- An external Python consumer independently imported the relocated archive and verified that the original document is validated before environment substitution.
- Original environments, table input and row parameters are validated before merging. Missing or invalid expanded names and steps return Invalid.
