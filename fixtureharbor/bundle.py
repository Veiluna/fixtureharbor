"""Frozen synthetic scenario bundles: exact members, SHA256, no extraction."""

import hashlib
import io
from .outputs import preflight_outputs, write_new_artifacts
import zipfile
from pathlib import Path
from .core import canonical, encode_result, loads, Invalid, validate
from .environment import resolve
from .runner import run_suite

MEMBERS = {"scenario.json", "environment.json", "cases.json"}
LIMIT = 8 * 1024 * 1024


def freeze(path, scenario, environment, cases, inputs=()):
    preflight_outputs([path], inputs)
    run_suite(scenario, cases, environment)
    data = {
        "scenario.json": canonical(scenario).encode("utf-8"),
        "environment.json": canonical(environment).encode("utf-8"),
        "cases.json": canonical(cases).encode("utf-8"),
    }
    manifest = {
        name: hashlib.sha256(content).hexdigest() for name, content in data.items()
    }
    data["manifest.json"] = encode_result(
        {"format": "fixtureharbor-bundle-1", "sha256": manifest}
    ).encode("utf-8")
    if sum(len(content) for content in data.values()) > LIMIT:
        raise Invalid("bundle exceeds 8 MiB uncompressed limit")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, content in sorted(data.items()):
            info = zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    write_new_artifacts([(path, buffer.getvalue())], inputs)
    return manifest


def inspect_bundle(path):
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            if len(names) != 4 or set(names) != MEMBERS | {"manifest.json"}:
                raise Invalid("bundle has unexpected, duplicate, or missing files")
            if sum(i.file_size for i in archive.infolist()) > LIMIT:
                raise Invalid("bundle exceeds 8 MiB limit")
            data = {name: archive.read(name) for name in names}
    except (zipfile.BadZipFile, RuntimeError) as exc:
        raise Invalid("invalid bundle archive") from exc
    manifest = loads(data.pop("manifest.json").decode("utf-8"))
    if not isinstance(manifest, dict):
        raise Invalid("invalid bundle manifest")
    if not isinstance(manifest.get("sha256"), dict):
        raise Invalid("invalid bundle manifest")
    if (
        manifest.get("format") != "fixtureharbor-bundle-1"
        or set(manifest.get("sha256", {})) != MEMBERS
    ):
        raise Invalid("invalid bundle manifest")
    for name, content in data.items():
        if hashlib.sha256(content).hexdigest() != manifest["sha256"][name]:
            raise Invalid("bundle SHA256 mismatch: " + name)
    return {name[:-5]: loads(content.decode("utf-8")) for name, content in data.items()}


def replay(path):
    data = inspect_bundle(path)
    values = data["environment"]
    return run_suite(data["scenario"], data["cases"], values)
