# v1.12.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 97 cumulative tests passed.
- Python 3.14.7: 97 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `1b62c410980c2684c3d23892571b0f8e0ec931bcc6e80adbc094824045c0930e`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze reachable`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
