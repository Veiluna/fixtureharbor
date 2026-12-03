# v1.1.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 75 cumulative tests passed.
- Python 3.14.7: 75 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `96d1cc12d3a9ed23f337a87b9f1392ac12a89b11628bd2e0c63c6b08cf596376`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze routes`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
