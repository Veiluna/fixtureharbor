import copy, json, tempfile, unittest, subprocess, sys
from pathlib import Path
from fixtureharbor.core import Engine, Invalid, loads, validate


def sample():
    return {
        "name": "Synthetic order",
        "rules": [
            {
                "id": "create",
                "when": {"method": "POST", "path": "/orders"},
                "response": {"status": 201, "body": {"id": "order-demo", "total": 42}},
            }
        ],
    }
