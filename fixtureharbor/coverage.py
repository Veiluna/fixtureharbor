"""Coverage uses observed committed engine transitions, including misses."""

from collections import Counter


def coverage(scenario, result):
    hits = Counter()
    moves = Counter()
    misses = []
    for case in result["cases"]:
        for step in case["steps"]:
            actual = step["actual"]
            if actual["matched"]:
                hits[actual["rule"]] += 1
                moves[(actual["state_before"], actual["state"], actual["rule"])] += 1
            else:
                misses.append(
                    {
                        "case": case["name"],
                        "step": step["index"],
                        "request": step["request"],
                        "state": actual["state"],
                    }
                )
    return {
        "rules": [{"id": r["id"], "hits": hits[r["id"]]} for r in scenario["rules"]],
        "unhit": [r["id"] for r in scenario["rules"] if not hits[r["id"]]],
        "misses": misses,
        "transitions": [
            {"from": a, "to": b, "rule": r, "count": n}
            for (a, b, r), n in sorted(moves.items())
        ],
    }
