# v1.17.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 107 cumulative tests passed.
- Python 3.14.7: 107 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `0c76d46ce60b678d3b2694e013c594fdbfb53939a1c8cfa311a25a079c754125`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze state-switches`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
