# v1.19.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 113 cumulative tests passed.
- Python 3.14.7: 113 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `6c3ebe8b7227f7443959430f339d60d8469cf955083d74afb0cbf4c1fdecafa4`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze case-coverage`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
