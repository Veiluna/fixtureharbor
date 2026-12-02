"""Isolated cases with expected/actual evidence for every step."""

from .core import Engine, Invalid, equal, keys, canonical, validate_json


def run_case(scenario, case):
    canonical(case)
    keys(case, {"name", "steps"}, "case")
    if (
        not isinstance(case.get("name"), str)
        or not case["name"]
        or not isinstance(case.get("steps"), list)
        or not case["steps"]
    ):
        raise Invalid("case needs name and steps")
    engine = Engine(scenario)
    records = []
    for index, step in enumerate(case["steps"]):
        keys(step, {"request", "expect"}, "step")
        if "request" not in step:
            raise Invalid("step.request required")
        expected = step.get("expect", {})
        keys(
            expected,
            {"status", "body", "headers", "state", "rule", "matched"},
            "expect",
        )
        actual = engine.step(step["request"])
        observed = dict(
            actual["response"],
            state=actual["state"],
            rule=actual["rule"],
            matched=actual["matched"],
        )
        failures = [
            {
                "field": k,
                "expected": v,
                "actual": observed.get(k),
                "missing": k not in observed,
            }
            for k, v in expected.items()
            if k not in observed or not equal(v, observed[k])
        ]
        records.append(
            {
                "index": index + 1,
                "request": step["request"],
                "expected": expected,
                "actual": actual,
                "failures": failures,
                "passed": not failures,
            }
        )
    return {
        "name": case["name"],
        "passed": all(r["passed"] for r in records),
        "steps": records,
    }


def run_suite(scenario, cases):
    validate_json(cases)
    if not isinstance(cases, list) or not cases:
        raise Invalid("cases must be a nonempty array")
    results = [run_case(scenario, case) for case in cases]
    return {"passed": all(r["passed"] for r in results), "cases": results}
