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
python fixtureharbor.pyz plan plan.json --scenario scenario.json --cases cases.json -o result.json
```

All suites and cases start from the scenario initial state. Table-case expansion follows the existing core runner. Every selected case must satisfy final_state; it does not inspect only the last case. Names must be unique. Receipts contain expected-value hashes rather than expected raw data. Suite policy verdicts use an empty case name in receipt diffs.

## Preview without execution

```sh
python fixtureharbor.pyz plan-preview plan.json
```

The bundled demo includes the same validated plan preview.
