"""Isolated cases with expected/actual evidence for every step."""

from .core import Engine, Invalid, equal, keys, canonical, validate_json


def validate_case_structure(case, *, allow_empty=False):
    canonical(case)
    keys(case, {"name", "steps"}, "case")
    if (
        not isinstance(case.get("name"), str)
        or not case["name"]
        or not isinstance(case.get("steps"), list)
        or (not allow_empty and not case["steps"])
    ):
        raise Invalid("case needs name and steps")
    for step in case["steps"]:
        keys(step, {"request", "expect"}, "step")
        if "request" not in step:
            raise Invalid("step.request required")
        keys(
            step.get("expect", {}),
            {"status", "body", "headers", "state", "rule", "matched"},
            "expect",
        )


def run_case(scenario, case):
    validate_case_structure(case)
    engine = Engine(scenario)
    records = []
    for index, step in enumerate(case["steps"]):
        expected = step.get("expect", {})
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


def run_suite(scenario, cases, environment=None):
    validate_json(cases)
    return _run_cases(scenario, cases, environment)


def run_single_case_suite(scenario, case, environment=None):
    validate_json(case)
    return _run_cases(scenario, [case], environment)


def _run_cases(scenario, cases, environment):
    if not isinstance(cases, list) or not cases:
        raise Invalid("cases must be a nonempty array")
    from .environment import resolve, validate_environment

    environment = {} if environment is None else environment
    validate_environment(environment)
    results = []
    resolved_scenarios = []
    for case in cases:
        if not isinstance(case, dict):
            raise Invalid("case must be an object")
        if "rows" not in case:
            document = resolve(scenario, environment)
            resolved_scenarios.append(document)
            results.append(run_case(document, resolve(case, environment)))
            continue
        keys(case, {"name", "steps", "rows"}, "table case")
        if "name" not in case or "steps" not in case:
            raise Invalid("case needs name and steps")
        if not isinstance(case["rows"], list) or not case["rows"]:
            raise Invalid("rows must be a nonempty array")
        for index, row in enumerate(case["rows"]):
            validate_environment(row)
            row = environment | row
            expanded = resolve({"name": case["name"], "steps": case["steps"]}, row)
            document = resolve(scenario, row)
            resolved_scenarios.append(document)
            row_result = run_case(document, expanded)
            row_result["name"] += " [row " + str(index + 1) + "]"
            results.append(row_result)
    result = {"passed": all(r["passed"] for r in results), "cases": results}
    from .coverage import coverage

    catalog = {
        rule["id"]: rule
        for document in resolved_scenarios
        for rule in document["rules"]
    }
    result["coverage"] = coverage({"rules": list(catalog.values())}, result)
    return result
