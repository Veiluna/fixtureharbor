# v1.8.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 89 cumulative tests passed.
- Python 3.14.7: 89 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `13184f112af07d88d578420d74e7277e88668efab72588e4471a83ce64399934`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze route-clusters`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
