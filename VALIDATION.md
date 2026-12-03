# v1.4.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 81 cumulative tests passed.
- Python 3.14.7: 81 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `9aaaf97d91624e917ef5f4e83cc0482bc423ef6a8cd7ba9363f7a072fc2577a5`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze constraints`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
