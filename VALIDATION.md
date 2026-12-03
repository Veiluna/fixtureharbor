# v1.9.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 91 cumulative tests passed.
- Python 3.14.7: 91 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `555f191ca080f75183acd79a90c7fc20a5e7e2a292350724fd55df6146f6f501`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze priorities`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
