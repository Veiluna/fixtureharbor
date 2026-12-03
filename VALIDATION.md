# v1.14.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 101 cumulative tests passed.
- Python 3.14.7: 101 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `19d8c8b13ad66d5f8b3e6d70bbeb667cb7c2d4ba12af1d909e9abf9bf8da6c8a`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze no-incoming`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
