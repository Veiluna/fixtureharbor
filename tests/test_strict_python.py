import hashlib
import tempfile
import unittest
from pathlib import Path

from fixtureharbor.core import (
    Engine,
    Invalid,
    canonical,
    loads,
    validate,
    validate_request,
)
from fixtureharbor.environment import resolve
from fixtureharbor.runner import run_case, run_suite
from fixtureharbor.store import Store


def scenario():
    return {
        "name": "港🌊",
        "rules": [
            {
                "id": "go",
                "when": {"method": "GET", "path": "/go"},
                "response": {"status": 200, "body": "海"},
            }
        ],
    }


class StrictNativeJSON(unittest.TestCase):
    def test_python_only_types_rejected_before_conversion(self):
        class Number(int):
            pass

        class Text(str):
            pass

        class Sequence(list):
            pass

        class Mapping(dict):
            pass

        for value in [
            (1,),
            {1: "a"},
            {True: "b"},
            {None: 1},
            {1.5: 1},
            {Text("a"): 1},
            {"array": [{5: True}]},
            set(),
            {3},
            b"data",
            object(),
            Number(3),
            Text("foo"),
            Sequence([1]),
            Mapping(a=2),
            float("nan"),
            float("inf"),
            float("-inf"),
        ]:
            with self.subTest(value=type(value).__name__):
                for operation in (
                    canonical,
                    lambda v: resolve(v, {}),
                    lambda v: resolve("input", {"unused": v}),
                ):
                    with self.assertRaises(Invalid):
                        operation(value)

    def test_native_adapters_reject_nested_python_values(self):
        request = {"method": "GET", "path": "/go", "body": [{5: "changed"}]}
        case = {
            "name": "bad",
            "steps": [
                {"request": {"method": "GET", "path": "/go"}, "expect": {"body": (3,)}}
            ],
        }
        bad = scenario()
        bad["rules"][0]["response"]["body"] = {None: "bad"}
        for operation in (
            lambda: validate(bad),
            lambda: validate_request(request),
            lambda: Engine(scenario()).step(request),
            lambda: run_case(scenario(), case),
            lambda: run_suite(scenario(), [case]),
        ):
            with self.assertRaises(Invalid):
                operation()

    def test_reference_cycles_and_excessive_depth_are_invalid(self):
        cycle = []
        cycle.append({"cycle": cycle})
        for depth in [550, 1020]:
            deep = "port"
            for _ in range(depth):
                deep = [deep]
            for value in [deep, cycle]:
                with self.subTest(depth=depth), self.assertRaises(Invalid):
                    resolve(value, {})
                with self.assertRaises(Invalid):
                    canonical(value)
            with self.assertRaises(Invalid):
                loads("[" * depth + "0" + "]" * depth)

    def test_valid_shared_values_preserve_canonical_bytes_and_version_hash(self):
        shared = [None, False, True, 0, -7, 1.25, -0.0, "海🌊"]
        value = {"b": shared, "a": shared}
        self.assertEqual(
            canonical(value),
            '{"a":[null,false,true,0,-7,1.25,-0.0,"海🌊"],"b":[null,false,true,0,-7,1.25,-0.0,"海🌊"]}',
        )
        self.assertEqual(resolve(value, {}), value)
        encoded = '{"name":"港🌊","rules":[{"id":"go","response":{"body":"海","status":200},"when":{"method":"GET","path":"/go"}}]}'
        with tempfile.TemporaryDirectory() as directory:
            db = Store(Path(directory) / "library.db")
            digest = db.add(scenario())
            self.assertEqual(
                digest, hashlib.sha256(encoded.encode("utf-8")).hexdigest()
            )
            self.assertEqual(db.get(digest), scenario())

    def test_table_validates_raw_steps_requests_expectations_and_overlays(self):
        request = {"method": "GET", "path": "/go"}
        for step in [
            {1: "bad"},
            {"request": dict(request, body=(3,))},
            {"request": request, "expect": {None: False}},
        ]:
            with self.subTest(step=step), self.assertRaises(Invalid):
                run_suite(scenario(), [{"name": "a", "steps": [step], "rows": [{}]}])
        table = {"name": "a", "steps": [{"request": request}], "rows": [{"v": "ok"}]}
        with self.assertRaises(Invalid):
            run_suite(scenario(), [table], {"v": {2: "bad"}})
        with self.assertRaises(Invalid):
            run_suite(scenario(), [dict(table, rows=[{"v": (1,)}])], {})
