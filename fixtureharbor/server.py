"""Bounded loopback-only mock HTTP service; no upstream client exists."""

import ipaddress
import json
import uuid
import sqlite3
from importlib.resources import files
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from .core import Invalid, loads, load_envelope, encode_result, keys
from .store import Store

MAX_BODY = 1024 * 1024


def display(value):
    return json.dumps(value, ensure_ascii=True, indent=2, allow_nan=False)


def source_document(payload, name, default=None):
    source = name + "_source"
    if source in payload:
        if not isinstance(payload[source], str):
            raise Invalid(source + " must be JSON text")
        return loads(payload[source])
    if name in payload:
        return payload[name]
    return default


def result_display(result, total):
    result["total_steps"] = total
    for step in result["steps"]:
        step["expected_text"] = display(step["expected"])
        step["actual_text"] = display(step["actual"]["response"])
        step["failures_text"] = display(step["failures"])
    if "coverage" in result:
        result["coverage_text"] = display(result["coverage"])
    return result


def create_server(db, version, host="127.0.0.1", port=8765):
    try:
        if not ipaddress.ip_address(host).is_loopback:
            raise Invalid("only numeric loopback hosts are allowed")
    except ValueError as exc:
        raise Invalid("only numeric loopback hosts are allowed") from exc
    if ":" in host:
        raise Invalid("use IPv4 loopback, for example 127.0.0.1")
    store = Store(db)
    store.get(version)

    class Handler(BaseHTTPRequestHandler):
        server_version = "FixtureHarbor"

        def log_message(self, *args):
            pass

        def reply(self, status, value, extra=None):
            body = b"" if status in {204, 304} else encode_result(value).encode("utf-8")
            self.send_response(status)
            response_headers = {"content-type": "application/json; charset=utf-8"}
            response_headers.update(
                {key.lower(): value for key, value in (extra or {}).items()}
            )
            for key, val in response_headers.items():
                self.send_header(key, val)
            if status not in {204, 304}:
                self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def guard(self):
            expected = f"{host}:{self.server.server_port}"
            if self.headers.get_all("Host") != [expected]:
                raise Invalid("Host must exactly match loopback address and port")
            if len(self.headers.get_all("Origin", [])) > 1:
                raise Invalid("duplicate Origin")
            origin = self.headers.get("Origin")
            if origin is not None and origin != "http://" + expected:
                raise Invalid("cross-origin requests are forbidden")
            if self.headers.get("Transfer-Encoding"):
                raise Invalid("Transfer-Encoding is unsupported")
            values = self.headers.get_all("Content-Length", [])
            if len(values) > 1:
                raise Invalid("duplicate Content-Length")
            try:
                length = int(values[0]) if values else 0
            except ValueError as exc:
                raise Invalid("invalid Content-Length") from exc
            if length < 0 or length > MAX_BODY:
                raise Invalid("body exceeds 1 MiB limit")
            self.connection.settimeout(5)
            data = self.rfile.read(length)
            if len(data) != length:
                raise Invalid("incomplete body")
            return data

        def workbench(self, path, data):
            if self.command == "POST":
                payload = load_envelope(data.decode("utf-8"))
                if not isinstance(payload, dict):
                    raise Invalid("workbench payload must be an object")
            if (
                path
                in {
                    "/__fixtureharbor/",
                    "/__fixtureharbor/app.js",
                    "/__fixtureharbor/style.css",
                }
                and self.command == "GET"
            ):
                name = {
                    "/__fixtureharbor/": "index.html",
                    "/__fixtureharbor/app.js": "app.js",
                    "/__fixtureharbor/style.css": "style.css",
                }[path]
                body = files("fixtureharbor").joinpath("web", name).read_bytes()
                mime = {
                    "index.html": "text/html; charset=utf-8",
                    "app.js": "text/javascript; charset=utf-8",
                    "style.css": "text/css; charset=utf-8",
                }[name]
                self.send_response(200)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(body)))
                self.send_header(
                    "Content-Security-Policy",
                    "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
                )
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                self.wfile.write(body)
                return
            if path == "/__fixtureharbor/versions" and self.command == "GET":
                return self.reply(200, store.versions())
            if path == "/__fixtureharbor/environment-preview" and self.command == "POST":
                from .environment import validate_environment

                values = source_document(payload, "environment", {})
                validate_environment(values)
                return self.reply(200, {"keys": sorted(values)})
            if path == "/__fixtureharbor/import" and self.command == "POST":
                document = loads(payload["source"]) if "source" in payload else payload
                digest = store.add(document)
                return self.reply(200, {"version": digest, "name": document["name"]})
            if path == "/__fixtureharbor/scenario" and self.command == "POST":
                return self.reply(
                    200, {"source": display(store.get(payload["version"]))}
                )
            if path == "/__fixtureharbor/draft" and self.command == "POST":
                from .draft import change_draft

                environment = source_document(payload, "environment", {})
                return self.reply(200, change_draft(
                    source_document(payload, "case"), payload, environment
                ))
            if path == "/__fixtureharbor/run" and self.command == "POST":
                from .runner import run_case

                case = source_document(payload, "case")
                keys(case, {"name", "steps"}, "case")
                if not isinstance(case.get("steps"), list):
                    raise Invalid("case.steps must be an array")
                total = len(case["steps"])
                limit = payload.get("limit")
                if limit is not None:
                    if type(limit) is not int or limit < 1:
                        raise Invalid("limit must be a positive integer or null")
                    case = dict(case, steps=case["steps"][:limit])
                scenario = store.get(payload["version"])
                from .environment import resolve

                values = source_document(payload, "environment", {})
                scenario = resolve(scenario, values)
                case = resolve(case, values)
                result = run_case(scenario, case)
                from .coverage import coverage

                result["coverage"] = coverage(scenario, {"cases": [result]})
                return self.reply(200, result_display(result, total))
            if path == "/__fixtureharbor/compare" and self.command == "POST":
                from .compare import compare

                result = compare(
                    store.get(payload["before"]), store.get(payload["after"])
                )
                return self.reply(200, {"display_text": display(result)})
            if path == "/__fixtureharbor/report" and self.command == "POST":
                from .reporting import html_report
                from .runner import run_single_case_suite

                values = source_document(payload, "environment", {})
                result = run_single_case_suite(
                    store.get(payload["version"]),
                    source_document(payload, "case"),
                    values,
                )
                return self.reply(200, {"html": html_report(result)})
            if path == "/__fixtureharbor/trace" and self.command == "POST":
                from .trace import trace, trace_case

                values = source_document(payload, "environment", {})
                versions = payload["versions"]
                scenarios = [store.get(v) for v in versions]
                if "case_source" in payload or "case" in payload:
                    result = trace_case(
                        scenarios, source_document(payload, "case"), versions, values
                    )
                else:
                    result = trace(
                        scenarios, source_document(payload, "cases"), versions, values
                    )
                return self.reply(200, {"display_text": display(result)})
            return self.reply(404, {"error": "unknown workbench operation"})

        def handle_request(self):
            try:
                data = self.guard()
                parsed = urlsplit(self.path)
                if parsed.scheme or parsed.netloc:
                    raise Invalid("absolute request URLs are forbidden")
                if parsed.path.startswith("/__fixtureharbor/"):
                    return self.workbench(parsed.path, data)
                request = {
                    "method": self.command,
                    "path": parsed.path,
                    "query": parse_qs(parsed.query, keep_blank_values=True),
                    "headers": {},
                }
                for key, val in self.headers.items():
                    if key.lower() in request["headers"]:
                        raise Invalid("conflicting repeated request header: " + key)
                    request["headers"][key.lower()] = val
                if data:
                    try:
                        request["body"] = loads(data.decode("utf-8"))
                    except UnicodeError as exc:
                        raise Invalid("body must be UTF-8 JSON") from exc
                sid = self.headers.get("X-Fixture-Session", "default")
                result = store._consume_parsed_request(
                    sid,
                    request,
                    self.headers.get("X-Fixture-Key") or uuid.uuid4().hex,
                    version=version,
                )
                response = result["response"]
                self.reply(
                    response["status"], response.get("body"), response.get("headers")
                )
            except (
                Invalid,
                ValueError,
                OSError,
                KeyError,
                TypeError,
                AttributeError,
                sqlite3.Error,
            ) as exc:
                self.close_connection = True
                self.reply(400, {"error": str(exc)})

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = (
            handle_request
        )

    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    return server


def serve(db, version, host="127.0.0.1", port=8765):
    server = create_server(db, version, host, port)
    print(
        json.dumps({"url": f"http://{host}:{server.server_port}", "version": version}),
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
