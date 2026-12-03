# FixtureHarbor portable workflow

Plan JSON (`plan.json`):

```json
{
  "name": "Local rehearsal",
  "suites": [
    {
      "name": "smoke"
    }
  ]
}
```

Optional suite checks (all combine):

- `cases`: ["probe-case"] — nonempty unique existing case names.
- `require_rule`: "probe" — at least one hit within the suite.
- `forbid_rule`: "probe" — zero hits within the suite.
- `require_status`: 200 — at least one response with this status.
- `min_steps`: 1 — executed steps across selected cases.
- `max_unmatched`: 0 — maximum unmatched steps.
- `final_state`: "done" — every selected case must end here.
- `min_rules`: 1 — minimum distinct matched rules.

## Explicit synthetic inputs

`scenario.json`:

```json
{
  "name": "Synthetic local API",
  "rules": [
    {
      "id": "probe",
      "when": {
        "method": "GET",
        "path": "/probe"
      },
      "response": {
        "status": 200
      }
    }
  ]
}
```

`cases.json`:

```json
[
  {
    "name": "probe-case",
    "steps": [
      {
        "request": {
          "method": "GET",
          "path": "/probe"
        },
        "expect": {
          "status": 200
        }
      }
    ]
  }
]
```

```sh
python fixtureharbor.pyz plan plan.json --scenario scenario.json --cases cases.json -o result.json --receipt receipt.json
```

All suites and cases start from the scenario initial state. Table-case expansion follows the existing core runner. Every selected case must satisfy final_state; it does not inspect only the last case. Names must be unique. Receipts contain expected-value hashes rather than expected raw data. Suite policy verdicts use an empty case name in receipt diffs.
## Detached receipt comparison

Run the plan again with changed explicit local inputs and a new `--receipt after.json` path. Rename the first receipt to `before.json`. Copy only `fixtureharbor.pyz`, before.json, and after.json into a second directory:

```sh
python fixtureharbor.pyz receipt-diff before.json after.json -o changes.json --gate --html report.html
```

Neither original inputs nor a running server are needed for this command. Never overwrite or edit a receipt. SHA256 checks validate content integrity, not trust in its author.

The same entry point also reads native v2 `-o` results directly:

```sh
python fixtureharbor.pyz receipt-diff before-result.json after-result.json -o native-changes.json --gate
```

Native FixtureHarbor v2 reports have no integrity checksum or request-sequence identities. The reader retains observed suite counts. Step comparisons with missing identity evidence emit `comparable: false`, `new_failure: null` and `recovered: null`. In v3.8 and later the gate exits 2 for these comparisons. Native v3 results include a checksum, the SHA256 of the complete request prefix through each step, and the assertion identity. Different request prefixes, assertions or suite configurations make response steps incomparable. Policy rows match by suite and check name. Each carries `kind: policy` and `check`; additions and removals emit `policy_added` and `policy_removed`. Their verdict comparison uses the case selection and that check’s configuration. Policy rows omit HTTP response fields. Identity hashes exclude original bodies and headers but do not anonymize data.
