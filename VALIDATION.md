# v1.16.0 validation

- Acceptance introduced before implementation; preceding implementation failed it.
- Python 3.11.7: 105 cumulative tests passed.
- Python 3.14.7: 105 cumulative tests passed.
- Cross-interpreter reproducible PYZ: identical SHA256 `4ba49868ec7b2062283bd41d304c2277203bbe9baddbf7d2ad714f73c8aa3449`.
- Download-only empty-directory demo ran on both interpreters, parsed as JSON and created no other files.
- CLI: `python fixtureharbor.pyz analyze state-routes`.
- Independent fresh-session review pending.

- Ruff check passed for all new analysis code and cumulative acceptance tests.
- Demo uses dedicated invented analysis fixtures; prior sample/demo commands retained.
