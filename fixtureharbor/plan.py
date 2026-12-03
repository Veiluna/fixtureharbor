"""Portable multi-suite plans using the shared synthetic case runner."""

import copy
import hashlib

from .core import Invalid, canonical, validate, validate_json
from .runner import run_suite


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def named(value, field):
    if not isinstance(value, str) or not value.strip():
        raise Invalid(field + " must be a nonempty string")


def validate_plan(plan):
    canonical(plan)
    if not isinstance(plan, dict) or set(plan) != {"name", "suites"}:
        raise Invalid("plan needs name and suites only")
    named(plan["name"], "name")
    if not isinstance(plan["suites"], list) or not plan["suites"]:
        raise Invalid("suites must be a nonempty array")
    seen = set()
    for suite in plan["suites"]:
        if not isinstance(suite, dict) or set(suite) - ({"name"} | set(OPTIONS)):
            raise Invalid("unknown suite field")
        named(suite.get("name"), "suite.name")
        if suite["name"] in seen:
            raise Invalid("duplicate suite name")
        seen.add(suite["name"])
        for field, validator in OPTIONS.items():
            if field in suite:
                validator(suite[field])
    return copy.deepcopy(plan)


def execute_plan(scenario, cases, plan, *, include_preview=False):
    plan = validate_plan(plan)
    validate(scenario)
    validate_json(cases)
    if not isinstance(cases, list) or not cases:
        raise Invalid("cases must be nonempty")
    names = [c.get("name") for c in cases if isinstance(c, dict)]
    if (
        len(names) != len(cases)
        or any(not isinstance(n, str) or not n for n in names)
        or len(set(names)) != len(names)
    ):
        raise Invalid("case names must be nonempty and unique")
    suites = []
    for suite in plan["suites"]:
        selected = cases
        if "cases" in suite:
            missing = set(suite["cases"]) - set(names)
            if missing:
                raise Invalid("selected case is absent")
            selected = [c for c in cases if c["name"] in suite["cases"]]
        result = run_suite(scenario, selected)
        records = []
        for case in result["cases"]:
            records.append(
                {
                    "name": case["name"],
                    "passed": case["passed"],
                    "steps": [
                        {
                            "index": s["index"],
                            "passed": s["passed"],
                            "kind": "response",
                            "rule": s["actual"]["rule"],
                            "matched": s["actual"]["matched"],
                            "status": s["actual"]["response"]["status"],
                            "state": s["actual"]["state"],
                            "state_before": s["actual"]["state_before"],
                            "request_prefix_sha256": digest(
                                [
                                    prior["request"]
                                    for prior in case["steps"][: s["index"]]
                                ]
                            ),
                            "assertion": digest(s["expected"]),
                        }
                        for s in case["steps"]
                    ],
                }
            )
        record_names = [c["name"] for c in records]
        if len(set(record_names)) != len(record_names):
            raise Invalid("expanded case names collide")
        evidence = {"cases": records, "steps": [s for c in records for s in c["steps"]]}
        checks = []
        for field, check in CHECKS.items():
            if field in suite:
                checks.append({"check": field, "passed": check(evidence, suite[field])})
        suites.append(
            {
                "name": suite["name"],
                "config": suite,
                "cases": records,
                "checks": checks,
                "passed": result["passed"] and all(c["passed"] for c in checks),
            }
        )
    result = {
        "format": "fixtureharbor-plan/1",
        "name": plan["name"],
        "source": "offline synthetic rehearsal",
        "scenario_sha256": digest(scenario),
        "passed": all(s["passed"] for s in suites),
        "suites": suites,
    }
    if include_preview:
        result["plan_preview"] = preview_plan(plan)
    result["integrity_sha256"] = digest(result)
    return result


OPTIONS = {}
CHECKS = {}


def case_names(value):
    if (
        not isinstance(value, list)
        or not value
        or any(not isinstance(v, str) for v in value)
        or len(set(value)) != len(value)
    ):
        raise Invalid("cases must be unique nonempty names")
    for name in value:
        named(name, "case")


OPTIONS["cases"] = case_names


def required_rule(value):
    named(value, "require_rule")


OPTIONS["require_rule"] = required_rule
CHECKS["require_rule"] = lambda evidence, value: any(
    s["rule"] == value for s in evidence["steps"]
)


def forbidden_rule(value):
    named(value, "forbid_rule")


OPTIONS["forbid_rule"] = forbidden_rule
CHECKS["forbid_rule"] = lambda evidence, value: all(
    s["rule"] != value for s in evidence["steps"]
)


def required_status(value):
    if type(value) is not int or not 100 <= value <= 599:
        raise Invalid("require_status must be an HTTP status integer")


OPTIONS["require_status"] = required_status
CHECKS["require_status"] = lambda evidence, value: any(
    s["status"] == value for s in evidence["steps"]
)


def minimum_steps(value):
    if type(value) is not int or value < 0:
        raise Invalid("min_steps must be a nonnegative integer")


OPTIONS["min_steps"] = minimum_steps
CHECKS["min_steps"] = lambda evidence, value: len(evidence["steps"]) >= value


def maximum_unmatched(value):
    if type(value) is not int or value < 0:
        raise Invalid("max_unmatched must be a nonnegative integer")


OPTIONS["max_unmatched"] = maximum_unmatched
CHECKS["max_unmatched"] = lambda evidence, value: (
    sum(not s["matched"] for s in evidence["steps"]) <= value
)


def required_final_state(value):
    named(value, "final_state")


OPTIONS["final_state"] = required_final_state
# Explicit all-case semantics, never an accidental last-case state.
CHECKS["final_state"] = lambda evidence, value: all(
    c["steps"][-1]["state"] == value for c in evidence["cases"]
)


def minimum_rules(value):
    if type(value) is not int or value < 0:
        raise Invalid("min_rules must be a nonnegative integer")


OPTIONS["min_rules"] = minimum_rules
CHECKS["min_rules"] = lambda evidence, value: (
    len({s["rule"] for s in evidence["steps"] if s["matched"]}) >= value
)


def preview_plan(plan):
    checked = validate_plan(plan)
    return {
        "valid": True,
        "name": checked["name"],
        "suites": [s["name"] for s in checked["suites"]],
        "plan_sha256": digest(checked),
    }
