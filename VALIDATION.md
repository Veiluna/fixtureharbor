# v1.15.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 103 cumulative tests passed.
- Python 3.14.7: 103 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `c48e8eecbe54da252789cb62105fd3e3985052bb3d4391a77ed5e9790df85979`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze state-matrix`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
