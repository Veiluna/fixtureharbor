# v1.0.0 — Cross-version regression tracing

This release adds **Cross-version regression tracing** to FixtureHarbor. It contains the cumulative capabilities documented on the README and an independently runnable standard-library zipapp.

Acceptance: `tests/test_20.py` was introduced before its implementation, then the cumulative suite was run. Build: `python build.py`; attachment: `fixtureharbor.pyz`. See `VALIDATION.md` for recorded results. Python minimum: 3.11. License: MIT.

Accepted independent-review regressions were added before fixes: strict numeric overflow, lossless browser source/results, protected artifact publication and XML 1.0 fields, freeze/replay size symmetry.
