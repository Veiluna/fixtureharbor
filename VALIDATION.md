# v1.2.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 77 cumulative tests passed.
- Python 3.14.7: 77 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `d6a3e959d0676acdd36bf6590247e4e719adeebf7927f572648c52373fa9be49`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze methods`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
