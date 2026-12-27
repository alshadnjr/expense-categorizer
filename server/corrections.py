import os
import sqlite3
import sys
from contextlib import closing

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ml"))
from merchants import merchant_key  # noqa: E402 (needs the ml folder on the path)

SCHEMA = """
CREATE TABLE IF NOT EXISTS corrections (
    id INTEGER PRIMARY KEY,
    merchant TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


class ConflictingCorrections(ValueError):
    pass


class CorrectionStore:
    """Categories the user has taught, keyed by merchant name only.

    Full descriptions are never stored, because they can hold personal details.
    """

    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with closing(self._connect()) as db, db:
            db.execute(SCHEMA)

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        return db

    def save(self, items):
        merchants = {}
        for description, category in items:
            key = merchant_key(description)
            if merchants.setdefault(key, category) != category:
                raise ConflictingCorrections(f"{key} was given two different categories")
        with closing(self._connect()) as db, db:
            db.executemany(
                """INSERT INTO corrections (merchant, category) VALUES (?, ?)
                   ON CONFLICT (merchant) DO UPDATE
                   SET category = excluded.category, updated_at = CURRENT_TIMESTAMP""",
                merchants.items(),
            )
        return len(merchants)

    def all(self):
        with closing(self._connect()) as db:
            rows = db.execute("SELECT id, merchant, category, updated_at FROM corrections ORDER BY merchant")
            return [dict(row) for row in rows]

    def as_lookup(self):
        return {row["merchant"]: row["category"] for row in self.all()}

    def delete(self, correction_id):
        with closing(self._connect()) as db, db:
            return db.execute("DELETE FROM corrections WHERE id = ?", (correction_id,)).rowcount > 0
