"""SQLite library addressed by canonical validated content, never filenames."""

import hashlib
import sqlite3
from contextlib import contextmanager
from .core import check_unicode, canonical, loads, validate, Invalid


class Store:
    def __init__(self, path):
        self.path = str(path)
        with self.connect() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS versions (digest TEXT PRIMARY KEY, name TEXT NOT NULL, document TEXT NOT NULL)"
            )

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=15)
        try:
            with db:
                yield db
        finally:
            db.close()

    def add(self, scenario):
        document = canonical(validate(scenario))
        digest = hashlib.sha256(document.encode("utf-8")).hexdigest()
        with self.connect() as db:
            db.execute(
                "INSERT OR IGNORE INTO versions VALUES (?,?,?)",
                (digest, scenario["name"], document),
            )
        return digest

    def get(self, digest):
        if not isinstance(digest, str):
            raise Invalid("version must be a string")
        check_unicode(digest)
        with self.connect() as db:
            row = db.execute(
                "SELECT document FROM versions WHERE digest=?", (digest,)
            ).fetchone()
        if row is None:
            raise Invalid("unknown scenario version: " + digest)
        return loads(row[0])

    def versions(self):
        with self.connect() as db:
            return [
                {"version": r[0], "name": r[1]}
                for r in db.execute("SELECT digest,name FROM versions ORDER BY digest")
            ]
