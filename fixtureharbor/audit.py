"""Portable checksummed rehearsal receipts; no requests or response bodies."""

from .core import Invalid
from .plan import digest


def save_receipt(result):
    body = {"format": "fixtureharbor-receipt/1", "suites": result["suites"]}
    return {"payload": body, "sha256": digest(body)}


def read_receipt(receipt):
    if isinstance(receipt, dict) and receipt.get("format") == "fixtureharbor-plan/1":
        body = {k: v for k, v in receipt.items() if k != "integrity_sha256"}
        if "integrity_sha256" in receipt and receipt["integrity_sha256"] != digest(
            body
        ):
            raise Invalid("invalid native report integrity")
        receipt = save_receipt(receipt)
    if (
        not isinstance(receipt, dict)
        or set(receipt) != {"payload", "sha256"}
        or digest(receipt["payload"]) != receipt["sha256"]
    ):
        raise Invalid("invalid receipt checksum")
    payload = receipt["payload"]
    if (
        not isinstance(payload, dict)
        or payload.get("format") != "fixtureharbor-receipt/1"
        or not isinstance(payload.get("suites"), list)
        or not payload["suites"]
    ):
        raise Invalid("invalid receipt format")
    rows = {}
    suites = set()
    for suite in payload["suites"]:
        if (
            not isinstance(suite, dict)
            or not isinstance(suite.get("name"), str)
            or not suite["name"]
            or suite["name"] in suites
            or not isinstance(suite.get("cases"), list)
            or not suite["cases"]
            or not isinstance(suite.get("config"), dict)
        ):
            raise Invalid("invalid or duplicate suite")
        suites.add(suite["name"])
        checks = suite.get("checks")
        if not isinstance(checks, list):
            raise Invalid("invalid suite policy evidence")
        for check in checks:
            if (
                not isinstance(check, dict)
                or set(check) != {"check", "passed"}
                or not isinstance(check["check"], str)
                or type(check["passed"]) is not bool
            ):
                raise Invalid("invalid policy verdict")
            name = check["check"]
            key = (suite["name"], "", name)
            if not name or name not in suite["config"] or key in rows:
                raise Invalid("duplicate or unconfigured policy")
            basis = {
                field: suite["config"][field]
                for field in ("cases", name)
                if field in suite["config"]
            }
            rows[key] = (
                basis,
                {
                    "kind": "policy",
                    "check": name,
                    "passed": check["passed"],
                    "assertion": digest(basis),
                },
            )
        case_names = set()
        for case in suite["cases"]:
            if (
                not isinstance(case, dict)
                or not isinstance(case.get("name"), str)
                or not case["name"]
                or case["name"] in case_names
                or not isinstance(case.get("steps"), list)
                or not case["steps"]
            ):
                raise Invalid("invalid or duplicate case")
            case_names.add(case["name"])
            for index, step in enumerate(case["steps"], 1):
                if (
                    not isinstance(step, dict)
                    or not {
                        "index",
                        "passed",
                        "rule",
                        "matched",
                        "status",
                        "state",
                        "assertion",
                    }
                    <= set(step)
                    or set(step)
                    - {
                        "index",
                        "passed",
                        "rule",
                        "matched",
                        "status",
                        "state",
                        "assertion",
                        "request_prefix_sha256",
                        "request_sha256",
                        "state_before",
                        "kind",
                    }
                ):
                    raise Invalid("invalid receipt step")
                if (
                    type(step["index"]) is not int
                    or step["index"] != index
                    or type(step["passed"]) is not bool
                    or type(step["matched"]) is not bool
                ):
                    raise Invalid("invalid step identity or verdict")
                if (
                    type(step["status"]) is not int
                    or not 100 <= step["status"] <= 599
                    or not isinstance(step["state"], str)
                    or (step["rule"] is not None and not isinstance(step["rule"], str))
                ):
                    raise Invalid("invalid step evidence")
                if (
                    not isinstance(step["assertion"], str)
                    or len(step["assertion"]) != 64
                    or any(c not in "0123456789abcdef" for c in step["assertion"])
                ):
                    raise Invalid("invalid assertion identity")
                prefix = step.get("request_prefix_sha256")
                if prefix is not None and (
                    not isinstance(prefix, str)
                    or len(prefix) != 64
                    or any(c not in "0123456789abcdef" for c in prefix)
                ):
                    raise Invalid("invalid request prefix identity")
                if (
                    "state_before" in step and not isinstance(step["state_before"], str)
                ) or ("kind" in step and step["kind"] != "response"):
                    raise Invalid("invalid response step evidence")
                key = (suite["name"], case["name"], index)
                rows[key] = (suite["config"], dict(step, kind="response"))
    return rows


def compare_receipts(before, after):
    left, right = read_receipt(before), read_receipt(after)
    rows = []
    for key in sorted(left.keys() | right.keys()):
        a, b = left.get(key), right.get(key)
        if a is None or b is None:
            if not key[1]:
                change = "policy_added" if a is None else "policy_removed"
                rows.append(
                    {
                        "suite": key[0],
                        "case": "",
                        "kind": "policy",
                        "check": key[2],
                        "change": change,
                        "comparable": False,
                        "reason": "policy has no matching verdict",
                        "new_failure": None,
                        "recovered": None,
                    }
                )
                continue
            for function in STRUCTURAL:
                row = function(key, a, b, left, right)
                if row is not None:
                    rows.append(row)
            continue
        comparable = (
            a[0] == b[0]
            and a[1]["assertion"] == b[1]["assertion"]
            and a[1]["kind"] == b[1]["kind"]
        )
        if a[1]["kind"] == "response":
            comparable = (
                comparable
                and a[1].get("request_prefix_sha256") is not None
                and a[1].get("request_prefix_sha256")
                == b[1].get("request_prefix_sha256")
            )
        row = {
            "suite": key[0],
            "case": key[1],
            "kind": a[1]["kind"],
            "comparable": comparable,
            "reason": None
            if comparable
            else "request identity, assertion or suite policy differs or is unknown",
            "new_failure": (a[1]["passed"] and not b[1]["passed"])
            if comparable
            else None,
            "recovered": (not a[1]["passed"] and b[1]["passed"])
            if comparable
            else None,
        }
        if row["kind"] == "response":
            row["step"] = key[2]
            for field, function in METRICS.items():
                row[field] = function(a[1], b[1])
        else:
            row["check"] = a[1]["check"]
        for function in COMPARABILITY:
            function(row, a, b)
        rows.append(row)
    names = sorted({key[0] for key in left.keys() | right.keys()})

    def observed(index, name):
        steps = [
            v[1]
            for k, v in index.items()
            if k[0] == name and v[1]["kind"] == "response"
        ]
        policies = [
            v[1] for k, v in index.items() if k[0] == name and v[1]["kind"] == "policy"
        ]
        return {
            "steps": len(steps),
            "failed_steps": sum(not s["passed"] for s in steps),
            "failed_policies": sum(not p["passed"] for p in policies),
            "request_identity_known_steps": sum(
                s.get("request_prefix_sha256") is not None for s in steps
            ),
        }

    counts = [
        {
            "suite": name,
            "before": observed(left, name),
            "after": observed(right, name),
            "semantics": "observed counts only; not a same-request regression claim",
        }
        for name in names
    ]
    return {
        "format": "fixtureharbor-receipt-diff/1",
        "steps": rows,
        "suite_counts": counts,
        "raw_values_included": False,
    }


METRICS = {}
STRUCTURAL = []
COMPARABILITY = []


def case_change(key, a, b, left, right):
    other = left if a is None else right
    if not any(k[:2] == key[:2] for k in other):
        return {
            "suite": key[0],
            "case": key[1],
            "step": key[2],
            "comparable": False,
            "change": "case_added" if a is None else "case_removed",
        }
    return None


STRUCTURAL.append(case_change)


METRICS["rule_changed"] = lambda a, b: a["rule"] != b["rule"]


METRICS["status_changed"] = lambda a, b: (
    {"before": a["status"], "after": b["status"]}
    if a["status"] != b["status"]
    else None
)


METRICS["state_changed"] = lambda a, b: (
    None
    if "state_before" not in a or "state_before" not in b
    else (
        {
            "before": {"from": a["state_before"], "to": a["state"]},
            "after": {"from": b["state_before"], "to": b["state"]},
        }
        if (a["state_before"], a["state"]) != (b["state_before"], b["state"])
        else None
    )
)


def step_change(key, a, b, left, right):
    other = left if a is None else right
    if any(k[:2] == key[:2] for k in other):
        return {
            "suite": key[0],
            "case": key[1],
            "step": key[2],
            "comparable": False,
            "change": "step_added" if a is None else "step_removed",
        }
    return None


STRUCTURAL.append(step_change)


def assertion_comparability(row, a, b):
    row["assertion_changed"] = a[1]["assertion"] != b[1]["assertion"]
    row["policy_changed"] = a[0] != b[0]
    if a[0] != b[0] or a[1]["assertion"] != b[1]["assertion"]:
        row.update(
            comparable=False,
            reason="suite policy or assertion changed",
            new_failure=None,
            recovered=None,
        )


COMPARABILITY.append(assertion_comparability)


def summarize(result):
    names = sorted({s["suite"] for s in result["steps"]})
    return [
        {
            "suite": name,
            "new_failures": sum(
                bool(s.get("new_failure"))
                for s in result["steps"]
                if s["suite"] == name
            ),
            "recovered": sum(
                bool(s.get("recovered")) for s in result["steps"] if s["suite"] == name
            ),
            "incomparable": sum(
                not s["comparable"] for s in result["steps"] if s["suite"] == name
            ),
        }
        for name in names
    ]


def gate(result):
    if any(not row["comparable"] for row in result["steps"]):
        return 2
    return int(any(row.get("new_failure", False) for row in result["steps"]))


def report(result):
    import json
    from html import escape

    safe = {
        "suites": len(summarize(result)),
        "new_failures": sum(bool(s.get("new_failure")) for s in result["steps"]),
        "recovered": sum(bool(s.get("recovered")) for s in result["steps"]),
        "incomparable": sum(not s["comparable"] for s in result["steps"]),
    }
    return (
        "<!doctype html><html><meta charset=utf-8><title>Rehearsal summary</title><h1>Rehearsal summary</h1><pre>"
        + escape(json.dumps(safe, sort_keys=True))
        + "</pre></html>"
    )
