"""Substitute only explicit synthetic JSON values, never process environment."""

import re
from .core import Invalid, validate_json

TOKEN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def validate_environment(values):
    validate_json(values)
    if not isinstance(values, dict) or any(
        not isinstance(k, str) or not re.fullmatch("[A-Za-z_][A-Za-z0-9_]*", k)
        for k in values
    ):
        raise Invalid("environment must map explicit names to synthetic JSON values")


def resolve(document, values):
    validate_json(document)
    validate_environment(values)

    def variable(name):
        if name not in values:
            raise Invalid("undefined synthetic variable: " + name)
        return values[name]

    def visit(value):
        if isinstance(value, dict):
            return {k: visit(v) for k, v in value.items()}
        if isinstance(value, list):
            return [visit(v) for v in value]
        if not isinstance(value, str):
            return value
        match = TOKEN.fullmatch(value)
        if match:
            return variable(match[1])

        def replace(match):
            item = variable(match[1])
            if not isinstance(item, str):
                raise Invalid(
                    "embedded synthetic variable must be a string: " + match[1]
                )
            return item

        return TOKEN.sub(replace, value)

    try:
        result = visit(document)
    except RecursionError as exc:
        raise Invalid("environment expansion exceeds the available stack") from exc
    validate_json(result)
    return result
