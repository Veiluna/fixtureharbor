# v1.11.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 95 cumulative tests passed.
- Python 3.14.7: 95 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `c3e6f784151e574ebaa7fe27d9e452c4f350126cbe4b2929d4f3c603ceab4484`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze transitions`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
