"""Command-line application. All JSON outputs are machine-readable."""

import argparse
import json
import sys
import sqlite3
from pathlib import Path
from .core import Engine, Invalid, loads, validate


def read(path):
    return loads(Path(path).read_text(encoding="utf-8"))


def emit(value):
    print(json.dumps(value, ensure_ascii=True, indent=2, allow_nan=False))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="fixtureharbor", description="Local synthetic API fixture workbench"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("validate", help="validate a scenario JSON file")
    p.add_argument("scenario")
    p = sub.add_parser("match", help="match one synthetic request")
    p.add_argument("scenario")
    p.add_argument("request")
    sub.add_parser("demo", help="run the bundled synthetic order example")
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            emit({"valid": True, "name": validate(read(args.scenario))["name"]})
        elif args.command == "match":
            emit(Engine(read(args.scenario)).step(read(args.request)))
        elif args.command == "demo":
            from importlib.resources import files

            scenario = loads(
                files("fixtureharbor")
                .joinpath("data", "orders.json")
                .read_text(encoding="utf-8")
            )
            emit(Engine(scenario).step({"method": "POST", "path": "/orders"}))
        return 0
    except (Invalid, OSError, KeyError, TypeError, UnicodeError, sqlite3.Error) as exc:
        emit({"error": str(exc)})
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
