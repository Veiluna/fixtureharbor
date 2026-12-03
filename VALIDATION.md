# v1.20.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 115 cumulative tests passed.
- Python 3.14.7: 115 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `24a461b50a4107a0ffd9fafd5b90530567177bac5cce676d1e4d422bec8e95bc`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze handoff`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
