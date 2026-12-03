# v1.5.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 83 cumulative tests passed.
- Python 3.14.7: 83 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `da9e18d9b081704eb42ba9e079a8721714c0dec2a17162d43c4c574ec904c1e5`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze headers`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
