# FixtureHarbor repository instructions

These instructions apply only inside this repository. The user authorizes autonomous implementation, independent review, fixes, re-review and release for this repository; do not request user approval for review findings here.

Keep the product local and synthetic: numeric loopback binds only, no upstream network, no environment or credential discovery. All adapters share core validation/matching/state transitions. Preserve strict JSON types, missing values, receipt identity, immutable version hashes and transaction boundaries.

Before implementation add a failing acceptance test. Run cumulative unittest discovery and build twice; verify identical SHA256. Verify Python 3.11 and a newer supported Python. Keep each release a real increment, with source, tests, bilingual README, current RELEASE_NOTES.md, MIT LICENSE and root fixtureharbor.pyz built by build.py. No bytecode, databases, secrets, absolute machine paths or generation tools in release source.

Use an independent fresh reviewer for every implementation, give the reviewer the actual source diff and complete test evidence, fix accepted defects autonomously, and obtain re-review before release. Publish only after independent review succeeds. Never describe simulated tests as real sockets or browser execution. Browser work needs a real Chromium run; record external request inventory and package-resource behavior outside the checkout.
