"""Reproducible zipapp: fixed timestamps, permissions, order, and no bytecode."""

from pathlib import Path
import hashlib
import zipfile


def build(destination=None):
    root = Path(__file__).resolve().parent
    destination = Path(destination) if destination else root / "fixtureharbor.pyz"
    names = ["__main__.py"] + [
        p.relative_to(root).as_posix()
        for p in (root / "fixtureharbor").rglob("*")
        if p.is_file() and p.suffix in {".py", ".html", ".js", ".css", ".json"}
    ]
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_STORED) as archive:
        for name in sorted(names):
            item = zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item, (root / name).read_bytes())
    return hashlib.sha256(destination.read_bytes()).hexdigest()


if __name__ == "__main__":
    print(build())
