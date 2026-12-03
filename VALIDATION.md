# v1.18.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 110 cumulative tests passed.
- Python 3.14.7: 110 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `edf93caf775af37e22772c8e2a49605cf81eb71813ff12988ea134d326627e62`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze case-routes`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
