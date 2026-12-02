"""Structural rule, response and transition comparisons by stable rule id."""

from .core import validate, equal


def compare(left, right):
    left = validate(left)
    right = validate(right)
    a = {r["id"]: r for r in left["rules"]}
    b = {r["id"]: r for r in right["rules"]}
    changes = []
    for rid in sorted(a.keys() | b.keys()):
        if rid not in a:
            changes.append({"rule": rid, "kind": "added", "after": b[rid]})
            continue
        if rid not in b:
            changes.append({"rule": rid, "kind": "removed", "before": a[rid]})
            continue
        fields = []
        for key in sorted(a[rid].keys() | b[rid].keys()):
            if (
                key not in a[rid]
                or key not in b[rid]
                or not equal(a[rid][key], b[rid][key])
            ):
                fields.append(
                    {
                        "field": key,
                        "before_present": key in a[rid],
                        "after_present": key in b[rid],
                        "before": a[rid].get(key),
                        "after": b[rid].get(key),
                    }
                )
        if fields:
            changes.append({"rule": rid, "kind": "changed", "fields": fields})
    metadata = [
        {"field": key, "before": left.get(key), "after": right.get(key)}
        for key in ("name", "initial", "states")
        if not equal(left.get(key), right.get(key))
    ]
    return {
        "equal": not changes and not metadata,
        "rules": changes,
        "scenario": metadata,
    }
