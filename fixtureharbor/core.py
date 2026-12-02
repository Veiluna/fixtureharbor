"""The shared validator and deterministic matching engine."""

import copy
import json
import math


class Invalid(ValueError):
    """A malformed scenario, request, or operation."""


MAX_JSON_DEPTH = 128


def check_unicode(value):
    if type(value) is not str:
        raise Invalid("JSON strings and object keys must be plain strings")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise Invalid("JSON strings cannot contain an unpaired surrogate") from exc


def validate_json(value):
    """Validate an original document at its own root."""
    _validate_json(value, MAX_JSON_DEPTH)


def _validate_json(value, max_depth):
    ancestors = set()

    def visit(item):
        kind = type(item)
        if item is None or kind is bool or kind is int:
            return
        if kind is str:
            check_unicode(item)
            return
        if kind is float:
            if not math.isfinite(item):
                raise Invalid("non-finite JSON number")
            return
        if kind is not list and kind is not dict:
            raise Invalid("expected a plain JSON value")
        marker = id(item)
        if marker in ancestors:
            raise Invalid("cyclic JSON container")
        if max_depth is not None and len(ancestors) >= max_depth:
            raise Invalid("JSON exceeds 128 nested containers")
        ancestors.add(marker)
        if kind is dict:
            for name, child in item.items():
                check_unicode(name)
                visit(child)
        else:
            for child in item:
                visit(child)
        ancestors.remove(marker)

    try:
        visit(value)
    except RecursionError as exc:
        raise Invalid("JSON nesting exceeds the available stack") from exc


def loads(text):
    return _decode_json(text, MAX_JSON_DEPTH)


def load_envelope(text):
    """Transport wraps each input document in one additional object."""
    return _decode_json(text, MAX_JSON_DEPTH + 1)


def load_receipt(text):
    """Read generated evidence, preserving JSON integrity without an input depth cap."""
    return _decode_json(text, None)


def _decode_json(text, max_depth):
    def finite_float(text):
        value = float(text)
        if not math.isfinite(value):
            raise Invalid("non-finite JSON number: " + text)
        return value

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                check_unicode(key)
                raise Invalid("duplicate JSON key: " + key)
            result[key] = value
        return result

    try:
        document = json.loads(
            text,
            object_pairs_hook=pairs,
            parse_float=finite_float,
            parse_constant=lambda value: (_ for _ in ()).throw(
                Invalid("non-finite JSON: " + value)
            ),
        )
        _validate_json(document, max_depth)
        return document
    except (ValueError, TypeError, RecursionError) as exc:
        raise Invalid(str(exc)) from exc


def canonical(value):
    validate_json(value)
    return encode_result(value)


def encode_result(value):
    """Encode validated data or application-generated evidence using canonical bytes."""
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
    except (ValueError, TypeError, RecursionError) as exc:
        raise Invalid(str(exc)) from exc


def keys(value, allowed, where):
    if not isinstance(value, dict):
        raise Invalid(where + " must be an object")
    extra = set(value) - set(allowed)
    if extra:
        raise Invalid(where + " unknown fields: " + ", ".join(sorted(extra)))


def validate(scenario):
    canonical(scenario)
    keys(scenario, {"name", "rules", "states", "initial"}, "scenario")
    if not isinstance(scenario.get("name"), str) or not scenario["name"]:
        raise Invalid("scenario.name required")
    if not isinstance(scenario.get("rules"), list) or not scenario["rules"]:
        raise Invalid("rules must be a nonempty array")
    states = scenario.get("states", ["default"])
    if (
        not isinstance(states, list)
        or not states
        or any(not isinstance(s, str) or not s for s in states)
        or len(set(states)) != len(states)
    ):
        raise Invalid("states must be unique nonempty strings")
    if scenario.get("initial", states[0]) not in states:
        raise Invalid("unknown initial state")
    ids = set()
    for rule in scenario["rules"]:
        keys(rule, {"id", "when", "response", "state", "next", "priority"}, "rule")
        rid = rule.get("id")
        if not isinstance(rid, str) or not rid or rid in ids:
            raise Invalid("rule ids must be unique nonempty strings")
        ids.add(rid)
        if type(rule.get("priority", 0)) is not int:
            raise Invalid("priority must be an integer")
        if any(rule[k] not in states for k in ("state", "next") if k in rule):
            raise Invalid("unknown rule state or next")
        when = rule.get("when")
        keys(when, {"method", "path", "body", "query", "headers"}, "when")
        validate_request(when)
        response = rule.get("response")
        keys(response, {"status", "body", "headers"}, "response")
        if (
            type(response.get("status")) is not int
            or not 200 <= response["status"] <= 599
        ):
            raise Invalid("response.status must be 200..599")
        if response["status"] in {204, 304} and response.get("body") is not None:
            raise Invalid("204 and 304 responses cannot have a body")
        if not isinstance(response.get("headers", {}), dict):
            raise Invalid("response.headers must be an object")
        headers(response.get("headers", {}))
        for name, value in response.get("headers", {}).items():
            if (
                not isinstance(name, str)
                or not isinstance(value, str)
                or not name
                or not name.isascii()
                or not all(c.isalnum() or c in "!#$%&'*+-.^_`|~" for c in name)
                or any(ord(c) < 32 or ord(c) > 255 or ord(c) == 127 for c in value)
            ):
                raise Invalid("invalid response header")
        if any(
            k.lower() in {"content-length", "transfer-encoding", "connection"}
            for k in response.get("headers", {})
        ):
            raise Invalid("reserved framing header")
    return copy.deepcopy(scenario)


def validate_request(request):
    validate_json(request)
    _validate_request_fields(request)


def _validate_request_fields(request):
    keys(request, {"method", "path", "body", "query", "headers"}, "request")
    if "headers" in request:
        headers(request["headers"])
    if "query" in request:
        query(request["query"])
    if not isinstance(request.get("method"), str) or not request["method"].isalpha():
        raise Invalid("request.method required")
    if (
        not isinstance(request.get("path"), str)
        or not request["path"].startswith("/")
        or "?" in request["path"]
        or "#" in request["path"]
    ):
        raise Invalid("path must start with /; query is separate")


def equal(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(
            equal(left[k], right[k]) for k in left
        )
    if isinstance(left, list):
        return len(left) == len(right) and all(equal(a, b) for a, b in zip(left, right))
    return left == right


def headers(value):
    if not isinstance(value, dict):
        raise Invalid("headers must be an object")
    result = {}
    for name, val in value.items():
        if (
            not isinstance(name, str)
            or not name
            or not name.isascii()
            or not all(c.isalnum() or c in "!#$%&'*+-.^_`|~" for c in name)
            or not isinstance(val, str)
            or any(ord(c) < 32 or ord(c) > 255 or ord(c) == 127 for c in val)
        ):
            raise Invalid("invalid header")
        key = name.lower()
        if key in result:
            raise Invalid("conflicting header names: " + name)
        result[key] = val
    return result


def query(value):
    if not isinstance(value, dict) or any(
        not isinstance(k, str)
        or not isinstance(v, list)
        or any(not isinstance(x, str) for x in v)
        for k, v in value.items()
    ):
        raise Invalid("query must map names to ordered arrays of strings")
    return value


def matches(when, request):
    return (
        when["method"].upper() == request["method"].upper()
        and when["path"] == request["path"]
        and all(
            headers(request.get("headers", {})).get(k) == v
            for k, v in headers(when.get("headers", {})).items()
        )
        and ("query" not in when or query(when["query"]) == request.get("query", {}))
        and (
            "body" not in when
            or ("body" in request and equal(when["body"], request["body"]))
        )
    )


class Engine:
    def __init__(self, scenario):
        self.scenario = validate(scenario)
        self.state = self.scenario.get(
            "initial", self.scenario.get("states", ["default"])[0]
        )

    def step(self, request):
        validate_json(request)
        return self._step_parsed_request(request)

    def _step_parsed_request(self, request):
        _validate_request_fields(request)
        before = self.state
        candidates = [
            r
            for r in self.scenario["rules"]
            if r.get("state", self.state) == self.state and matches(r["when"], request)
        ]
        if not candidates:
            return {
                "matched": False,
                "rule": None,
                "state_before": before,
                "state": self.state,
                "response": {
                    "status": 404,
                    "body": {"error": "no matching rule"},
                    "headers": {},
                },
            }
        highest = max(r.get("priority", 0) for r in candidates)
        candidates = [r for r in candidates if r.get("priority", 0) == highest]
        if len(candidates) > 1:
            raise Invalid("ambiguous rules: " + ", ".join(r["id"] for r in candidates))
        rule = candidates[0]
        self.state = rule.get("next", self.state)
        return {
            "matched": True,
            "rule": rule["id"],
            "state_before": before,
            "state": self.state,
            "response": copy.deepcopy(rule["response"]),
        }
