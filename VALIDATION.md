# v1.13.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 99 cumulative tests passed.
- Python 3.14.7: 99 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `ef664da4c24108dd27d9dff039052c806aca2e5d39a5d3392075cd4f78560c64`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze terminal-states`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
