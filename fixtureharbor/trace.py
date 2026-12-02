"""Locate the first observable response/state divergence from a baseline."""

from .core import equal, Invalid
from .runner import run_suite, run_single_case_suite


def trace(scenarios, cases, labels=None, environment=None):
    return _trace(scenarios, cases, labels, environment, run_suite)


def trace_case(scenarios, case, labels=None, environment=None):
    return _trace(scenarios, case, labels, environment, run_single_case_suite)


def _trace(scenarios, cases, labels, environment, run):
    if not isinstance(scenarios, list) or len(scenarios) < 2:
        raise Invalid("trace requires at least two scenario versions")
    labels = labels or [str(i + 1) for i in range(len(scenarios))]
    if len(labels) != len(scenarios):
        raise Invalid("trace labels must match version count")
    results = [run(s, cases, environment) for s in scenarios]
    baseline = results[0]
    versions = []
    for label, result in zip(labels[1:], results[1:]):
        first = None
        if len(result["cases"]) != len(baseline["cases"]):
            raise Invalid("case expansion changed across versions")
        for left, right in zip(baseline["cases"], result["cases"]):
            for a, b in zip(left["steps"], right["steps"]):
                expected = {
                    k: a["actual"][k] for k in ("response", "state_before", "state")
                }
                actual = {
                    k: b["actual"][k] for k in ("response", "state_before", "state")
                }
                if not equal(expected, actual):
                    first = {
                        "case": left["name"],
                        "step": a["index"],
                        "request": a["request"],
                        "baseline": expected,
                        "actual": actual,
                    }
                    break
            if first:
                break
        versions.append(
            {
                "version": label,
                "same": first is None,
                "first_deviation": first,
                "assertions_passed": result["passed"],
            }
        )
    return {
        "baseline": labels[0],
        "versions": versions,
        "first_deviating_version": next(
            (v["version"] for v in versions if not v["same"]), None
        ),
    }
