"""SQLite library addressed by canonical validated content, never filenames."""

import hashlib
import sqlite3
from contextlib import contextmanager
from .core import (
    check_unicode,
    canonical,
    loads,
    validate,
    validate_json,
    encode_result,
    load_receipt,
    Invalid,
    Engine,
)


class Store:
    def __init__(self, path):
        self.path = str(path)
        with self.connect() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, version TEXT NOT NULL, state TEXT NOT NULL)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS receipts (session TEXT NOT NULL, key TEXT NOT NULL, request TEXT NOT NULL, result TEXT NOT NULL, PRIMARY KEY(session,key))"
            )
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

    def _pin(self, db, session_id, version):
        if not isinstance(session_id, str) or not session_id or len(session_id) > 200:
            raise Invalid("session id must be 1..200 characters")
        check_unicode(session_id)
        if version is not None:
            check_unicode(version)
        row = db.execute(
            "SELECT version,state FROM sessions WHERE id=?", (session_id,)
        ).fetchone()
        if row is not None:
            if version is not None and row[0] != version:
                raise Invalid("session already pinned to another version")
            return row
        if version is None:
            raise Invalid("unknown session")
        initial = Engine(self.get(version)).state
        db.execute(
            "INSERT INTO sessions VALUES (?,?,?)", (session_id, version, initial)
        )
        return version, initial

    def session(self, session_id, version):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            self._pin(db, session_id, version)
        return session_id

    def consume(self, session_id, request, key, *, version=None):
        validate_json(request)
        return self._consume_parsed_request(session_id, request, key, version=version)

    def _consume_parsed_request(self, session_id, request, key, *, version):
        """Consume a validated JSON request or an HTTP request with a parsed body."""
        if not isinstance(key, str) or not key or len(key) > 200:
            raise Invalid("receipt key must be 1..200 characters")
        check_unicode(key)
        fingerprint = encode_result(request)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            pinned_version, state = self._pin(db, session_id, version)
            receipt = db.execute(
                "SELECT request,result FROM receipts WHERE session=? AND key=?",
                (session_id, key),
            ).fetchone()
            if receipt:
                if receipt[0] != fingerprint:
                    raise Invalid("receipt key reused for a different request")
                return load_receipt(receipt[1])
            engine = Engine(self.get(pinned_version))
            engine.state = state
            result = engine._step_parsed_request(request)
            db.execute(
                "UPDATE sessions SET state=? WHERE id=?", (engine.state, session_id)
            )
            db.execute(
                "INSERT INTO receipts VALUES (?,?,?,?)",
                (session_id, key, fingerprint, encode_result(result)),
            )
            return result
