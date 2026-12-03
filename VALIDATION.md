# v1.6.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 85 cumulative tests passed.
- Python 3.14.7: 85 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `6961f091a4d94c6eb0e6dc2b816f2747832d61da850e6ff61b73585c415553b3`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze query-keys`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
