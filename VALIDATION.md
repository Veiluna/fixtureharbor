# v1.7.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 87 cumulative tests passed.
- Python 3.14.7: 87 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `a61812b1e777f19db46d2ada6cc0ca51c78fa6e586175f0054f2770aaf52655d`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze body-types`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
