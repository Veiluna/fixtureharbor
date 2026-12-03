# v1.3.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 79 cumulative tests passed.
- Python 3.14.7: 79 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `25025a816ee81182f6f8273e9a8bed184173f47b6c602d4d6f6c17db16170c52`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze statuses`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
