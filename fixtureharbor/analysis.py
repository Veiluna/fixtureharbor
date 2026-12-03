"""Structural catalogues and explicit synthetic rehearsal diagnostics."""

from collections import Counter, defaultdict

from .core import Invalid, canonical, validate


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
    if kind not in ("case-routes", "case-coverage"):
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


def methods(scenario, **options):
    tally = Counter(route(rule)[0] for rule in scenario["rules"])
    return [
        {"method": method, "rules": count} for method, count in sorted(tally.items())
    ]


def statuses(scenario, **options):
    tally = Counter(rule["response"]["status"] for rule in scenario["rules"])
    return [
        {"status": status, "rules": count} for status, count in sorted(tally.items())
    ]


def constraints(scenario, **options):
    return [
        {"rule": rule["id"], "constraints": sorted(rule["when"])}
        for rule in sorted(scenario["rules"], key=lambda r: r["id"])
    ]


def header_names(scenario, **options):
    grouped = defaultdict(list)
    for rule in scenario["rules"]:
        for name in rule["when"].get("headers", {}):
            grouped[name.lower()].append(rule["id"])
    return [
        {"header": name, "rules": sorted(ids)} for name, ids in sorted(grouped.items())
    ]


def query_keys(scenario, **options):
    grouped = defaultdict(list)
    for rule in scenario["rules"]:
        for name in rule["when"].get("query", {}):
            grouped[name].append(rule["id"])
    return [
        {"parameter": name, "rules": sorted(ids)}
        for name, ids in sorted(grouped.items())
    ]


def body_types(scenario, **options):
    names = {
        type(None): "null",
        bool: "boolean",
        int: "integer",
        float: "number",
        str: "string",
        list: "array",
        dict: "object",
    }
    tally = Counter(
        "omitted" if "body" not in r["when"] else names[type(r["when"]["body"])]
        for r in scenario["rules"]
    )
    return [{"type": kind, "rules": count} for kind, count in sorted(tally.items())]


def route_clusters(scenario, **options):
    return [row for row in routes(scenario) if len(row["rules"]) > 1]


def priorities(scenario, **options):
    groups = buckets(scenario, lambda r: (r.get("priority", 0),))
    return [
        {"priority": key[0], "rules": sorted(ids)}
        for key, ids in sorted(groups.items(), reverse=True)
    ]


def tie_candidates(scenario, **options):
    groups = buckets(scenario, lambda r: route(r) + (r.get("priority", 0),))
    return {
        "meaning": "structural candidates, not proven matching conflicts",
        "clusters": [
            {"method": method, "path": path, "priority": priority, "rules": sorted(ids)}
            for (method, path, priority), ids in sorted(groups.items())
            if len(ids) > 1
        ],
    }


def transitions(scenario, **options):
    return {
        "meaning": "structurally possible; request satisfiability and priority not evaluated",
        "edges": edges(scenario),
    }


def reachable(scenario, **options):
    seen, pending = {initial(scenario)}, [initial(scenario)]
    adjacency = defaultdict(set)
    for edge in edges(scenario):
        adjacency[edge["from"]].add(edge["to"])
    while pending:
        for destination in sorted(adjacency[pending.pop()]):
            if destination not in seen:
                seen.add(destination)
                pending.append(destination)
    return {
        "initial": initial(scenario),
        "reachable": sorted(seen),
        "unreachable": sorted(set(states(scenario)) - seen),
        "meaning": "structural possibility only; ignores matching and priority",
    }


def terminal_states(scenario, **options):
    links = edges(scenario)
    return {
        "terminal": sorted(set(states(scenario)) - {e["from"] for e in links}),
        "self_loop_only": sorted(
            s
            for s in states(scenario)
            if any(e["from"] == s for e in links)
            and all(e["to"] == s for e in links if e["from"] == s)
        ),
        "meaning": "implicit self loops count as outgoing edges",
    }


def no_incoming(scenario, **options):
    links = edges(scenario)
    incoming = {edge["to"] for edge in links}
    return {
        "states": sorted(set(states(scenario)) - incoming - {initial(scenario)}),
        "meaning": "includes self loops as incoming; not equivalent to unreachable",
    }


def state_matrix(scenario, **options):
    return [
        {
            "state": state,
            "rules": sorted(
                r["id"] for r in scenario["rules"] if r.get("state", state) == state
            ),
        }
        for state in sorted(states(scenario))
    ]


def state_routes(scenario, **options):
    return [
        {
            "state": state,
            "routes": routes(
                {
                    "rules": [
                        r for r in scenario["rules"] if r.get("state", state) == state
                    ]
                }
            ),
        }
        for state in sorted(states(scenario))
    ]


def state_switches(scenario, **options):
    return [edge for edge in edges(scenario) if edge["from"] != edge["to"]]


def case_routes(scenario, **options):
    from .runner import run_suite

    cases = options["cases"]
    if cases is None:
        raise Invalid("case-routes requires explicit cases")
    result = run_suite(scenario, cases)
    tally = Counter(
        (step["request"]["method"].upper(), step["request"]["path"])
        for case in result["cases"]
        for step in case["steps"]
    )
    return {
        "source": "executed isolated synthetic cases",
        "calls": [
            {"method": method, "path": path, "calls": count}
            for (method, path), count in sorted(tally.items())
        ],
    }


def case_coverage(scenario, **options):
    from .runner import run_suite

    cases = options["cases"]
    if cases is None:
        raise Invalid("case-coverage requires explicit cases")
    result = run_suite(scenario, cases)
    coverage = result["coverage"]
    return {
        "passed": result["passed"],
        "catalog_rules": len(coverage["rules"]),
        "declared_rule_templates": len(scenario["rules"]),
        "hit": sorted(row["id"] for row in coverage["rules"] if row["hits"]),
        "unhit": sorted(coverage["unhit"]),
        "miss_count": len(coverage["misses"]),
        "source": "executed isolated synthetic cases; no live service",
    }


def handoff(scenario, **options):
    import hashlib

    return {
        "scenario_sha256": hashlib.sha256(
            canonical(scenario).encode("utf-8")
        ).hexdigest(),
        "routes": routes(scenario),
        "methods": methods(scenario),
        "statuses": statuses(scenario),
        "reachability": reachable(scenario),
        "raw_bodies_included": False,
        "header_values_included": False,
        "source": "synthetic local scenario; not live service evidence",
    }


FEATURES = {
    "routes": routes,
    "methods": methods,
    "statuses": statuses,
    "constraints": constraints,
    "headers": header_names,
    "query-keys": query_keys,
    "body-types": body_types,
    "route-clusters": route_clusters,
    "priorities": priorities,
    "tie-candidates": tie_candidates,
    "transitions": transitions,
    "reachable": reachable,
    "terminal-states": terminal_states,
    "no-incoming": no_incoming,
    "state-matrix": state_matrix,
    "state-routes": state_routes,
    "state-switches": state_switches,
    "case-routes": case_routes,
    "case-coverage": case_coverage,
    "handoff": handoff,
}
