# v1.10.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 93 cumulative tests passed.
- Python 3.14.7: 93 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `817ae314a8c834320790837bf83d0a2388aa4d7f82b9ac948cd56e86811290f3`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze tie-candidates`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
