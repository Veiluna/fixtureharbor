"""Structural catalogues and explicit synthetic rehearsal diagnostics."""

from collections import defaultdict

from .core import Invalid, validate


def states(scenario):
    return scenario.get("states", ["default"])


def initial(scenario):
    return scenario.get("initial", states(scenario)[0])


def edges(scenario):
    return [
        {"from": state, "to": rule.get("next", state), "rule": rule["id"]}
        for state in states(scenario)
        for rule in scenario["rules"]
        if rule.get("state", state) == state
    ]


def route(rule):
    return rule["when"]["method"].upper(), rule["when"]["path"]


def buckets(scenario, fields):
    grouped = defaultdict(list)
    for rule in scenario["rules"]:
        grouped[tuple(fields(rule))].append(rule["id"])
    return grouped


def analyze(scenario, kind, *, cases=None):
    if kind not in FEATURES:
        raise Invalid("unknown analysis: " + str(kind))
    validate(scenario)
    result = FEATURES[kind](scenario, cases=cases)
    return {
        "analysis": kind,
        "source": "synthetic local scenario",
        "rule_count": len(scenario["rules"]),
        "data": result,
    }


def routes(scenario, **options):
    groups = buckets(scenario, route)
    return [
        {"method": method, "path": path, "rules": sorted(ids)}
        for (method, path), ids in sorted(groups.items())
    ]


FEATURES = {
    "routes": routes,
}
