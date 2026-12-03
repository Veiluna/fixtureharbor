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
    from .portable_cli import COMMANDS, main as portable_main
    arguments = sys.argv[1:] if argv is None else argv
    if arguments and arguments[0] in COMMANDS:
        try:
            return portable_main(arguments)
        except (ValueError, OSError, TypeError, KeyError, RecursionError, sqlite3.Error) as error:
            print(str(error), file=sys.stderr)
            return 2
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
    p = sub.add_parser("run", help="run isolated multi-step cases")
    p.add_argument("scenario")
    p.add_argument("cases")
    p = sub.add_parser("import", help="validate and store content-addressed version")
    p.add_argument("scenario")
    p.add_argument("--db", default="fixtureharbor.sqlite3")
    p = sub.add_parser("versions", help="list stored versions")
    p.add_argument("--db", default="fixtureharbor.sqlite3")
    p = sub.add_parser("session", help="create or consume a durable session")
    p.add_argument("version")
    p.add_argument("session")
    p.add_argument("--request")
    p.add_argument("--key")
    p.add_argument("--db", default="fixtureharbor.sqlite3")
    p = sub.add_parser("serve", help="serve loopback mock HTTP")
    p.add_argument("scenario")
    p.add_argument("--db", default="fixtureharbor.sqlite3")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p = sub.add_parser("resolve", help="resolve explicit synthetic environment JSON")
    p.add_argument("document")
    p.add_argument("environment")
    sub.choices["run"].add_argument(
        "--html", help="write standalone offline HTML report"
    )
    sub.choices["run"].add_argument("--junit", help="write JUnit XML")
    for command in ("validate", "match", "run", "serve"):
        sub.choices[command].add_argument(
            "--env", help="explicit synthetic JSON values"
        )
    p = sub.add_parser(
        "compare", help="compare scenario JSON rule/response/transition changes"
    )
    p.add_argument("before")
    p.add_argument("after")
    p = sub.add_parser("freeze", help="freeze scenario, environment, cases with SHA256")
    p.add_argument("scenario")
    p.add_argument("cases")
    p.add_argument("output")
    p.add_argument("--env")
    p = sub.add_parser("replay", help="verify every bundle file then run cases offline")
    p.add_argument("bundle")
    p = sub.add_parser(
        "trace", help="find first response/state deviation using the same cases"
    )
    p.add_argument("cases")
    p.add_argument("scenarios", nargs="+")
    p.add_argument("--env")
    from .analysis import FEATURES
    p = sub.add_parser("analyze", help="Offline synthetic scenario diagnostics")
    p.add_argument("kind", choices=sorted(FEATURES))
    p.add_argument("scenario", nargs="?", help="omit for bundled synthetic demo")
    p.add_argument("--cases", help="explicit synthetic cases; demo uses bundled cases")
    args = parser.parse_args(argv)

    def document(path):
        value = read(path)
        if getattr(args, "env", None):
            from .environment import resolve

            value = resolve(value, read(args.env))
        return value

    try:
        if args.command == "analyze":
            from .analysis import analyze
            from importlib.resources import files
            scenario = read(args.scenario) if args.scenario else loads(files("fixtureharbor").joinpath("data/analysis-scenario.json").read_text(encoding="utf-8"))
            cases = read(args.cases) if args.cases else None
            if args.scenario is None and args.cases is None:
                cases = loads(files("fixtureharbor").joinpath("data/analysis-cases.json").read_text(encoding="utf-8"))
            emit(analyze(scenario, args.kind, cases=cases))
        elif args.command == "validate":
            emit({"valid": True, "name": validate(document(args.scenario))["name"]})
        elif args.command == "match":
            emit(Engine(document(args.scenario)).step(document(args.request)))
        elif args.command == "demo":
            from importlib.resources import files

            scenario = loads(
                files("fixtureharbor")
                .joinpath("data", "orders.json")
                .read_text(encoding="utf-8")
            )
            from .runner import run_suite

            emit(
                run_suite(
                    scenario,
                    loads(
                        files("fixtureharbor")
                        .joinpath("data", "cases.json")
                        .read_text(encoding="utf-8")
                    ),
                )
            )
        elif args.command == "run":
            from .runner import run_suite
            from .outputs import preflight_outputs, write_new_artifacts

            inputs = [args.scenario, args.cases, args.env]
            destinations = [getattr(args, name, None) for name in ("junit", "html")]
            preflight_outputs([p for p in destinations if p], inputs)
            artifacts = []

            result = run_suite(
                read(args.scenario),
                read(args.cases),
                read(args.env) if args.env else {},
            )
            if args.html:
                from .reporting import html_report

                artifacts.append((args.html, html_report(result).encode("utf-8")))
            if args.junit:
                from .reporting import junit

                artifacts.append((args.junit, junit(result).encode("utf-8")))
            write_new_artifacts(artifacts, inputs)
            emit(result)
            return 0 if result["passed"] else 1
        elif args.command in {"import", "versions"}:
            from .store import Store

            store = Store(args.db)
            emit(
                {"version": store.add(read(args.scenario))}
                if args.command == "import"
                else store.versions()
            )
        elif args.command == "session":
            from .store import Store

            if args.request is None:
                Store(args.db).session(args.session, args.version)
                emit({"session": args.session, "version": args.version})
            else:
                if not args.key:
                    raise Invalid("--key is required with --request")
                request = read(args.request)
                emit(
                    Store(args.db).consume(
                        args.session, request, args.key, version=args.version
                    )
                )
        elif args.command == "serve":
            from .store import Store
            from .server import serve

            version = Store(args.db).add(document(args.scenario))
            serve(args.db, version, args.host, args.port)
        elif args.command == "resolve":
            from .environment import resolve

            emit(resolve(read(args.document), read(args.environment)))
        elif args.command == "compare":
            from .compare import compare

            emit(compare(read(args.before), read(args.after)))
        elif args.command == "freeze":
            from .bundle import freeze

            emit(
                freeze(
                    args.output,
                    read(args.scenario),
                    read(args.env) if args.env else {},
                    read(args.cases),
                    inputs=[args.scenario, args.cases, args.env],
                )
            )
        elif args.command == "replay":
            from .bundle import replay

            result = replay(args.bundle)
            emit(result)
            return 0 if result["passed"] else 1
        elif args.command == "trace":
            from .trace import trace
            from .environment import resolve

            values = read(args.env) if args.env else {}
            result = trace(
                [read(p) for p in args.scenarios],
                read(args.cases),
                args.scenarios,
                values,
            )
            emit(result)
            return 1 if result["first_deviating_version"] else 0
        return 0
    except (Invalid, OSError, KeyError, TypeError, UnicodeError, sqlite3.Error) as exc:
        emit({"error": str(exc)})
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
