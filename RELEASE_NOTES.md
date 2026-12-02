# v0.17.0 — JUnit and CI

This release adds **JUnit and CI** to FixtureHarbor. It contains the cumulative capabilities documented on the README and an independently runnable standard-library zipapp.

Acceptance: `tests/test_17.py` was introduced before its implementation, then the cumulative suite was run. Build: `python build.py`; attachment: `fixtureharbor.pyz`. See `VALIDATION.md` for recorded results. Python minimum: 3.11. License: MIT.

Accepted independent-review regressions were added before fixes: strict numeric overflow, lossless browser source/results, protected artifact publication and XML 1.0 fields.
