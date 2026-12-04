"""Snapshot-based local discovery. Only the adapter needs to know about the Coach."""
import hashlib
import json
import re
import sqlite3
from pathlib import Path

REGISTRY = Path(__file__).with_name("taxonomy.json")
SCHEMA = """
CREATE TABLE IF NOT EXISTS revision (
    digest TEXT PRIMARY KEY, qid TEXT NOT NULL, payload TEXT NOT NULL,
    cluster TEXT NOT NULL, concepts TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS revision_cluster ON revision(cluster);
CREATE TABLE IF NOT EXISTS member (
    snapshot TEXT NOT NULL, qid TEXT NOT NULL, digest TEXT NOT NULL REFERENCES revision,
    PRIMARY KEY(snapshot, qid)
);
CREATE TABLE IF NOT EXISTS checkpoint (
    snapshot TEXT PRIMARY KEY, position INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS current (slot INTEGER PRIMARY KEY CHECK(slot=1), snapshot TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS review (
    id INTEGER PRIMARY KEY, digest TEXT NOT NULL REFERENCES revision, reviewer TEXT NOT NULL,
    evidence TEXT NOT NULL, approved INTEGER NOT NULL, reviewed_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS review_digest ON review(digest, id);
CREATE VIEW IF NOT EXISTS candidates AS
    SELECT r.* FROM current c JOIN member m ON m.snapshot=c.snapshot JOIN revision r USING(digest);
CREATE VIEW IF NOT EXISTS published AS
    SELECT c.* FROM candidates c WHERE
    (SELECT approved FROM review WHERE digest=c.digest ORDER BY id DESC LIMIT 1)=1;
"""


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def fingerprint(value):
    return hashlib.sha256(value.encode()).hexdigest()


def connect(path):
    conn = sqlite3.connect(path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(SCHEMA)
    return conn


class Registry:
    """Deterministic offline processor. Unknown or ambiguous metadata remains available for review."""

    def __init__(self, path=REGISTRY):
        self.domains = json.loads(path.read_text(encoding="utf8"))
        self.version = fingerprint(encode(self.domains))
        self.terms = [(domain, term, re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)", re.I))
                      for domain, terms in self.domains.items() for term in terms]

    def classify(self, q):
        context = " ".join([q["title"], q["topic"], *q["tags"]])
        return [[domain, term] for domain, term, pattern in self.terms
                if (domain not in ("java", "python") or domain == q["stack"]) and pattern.search(context)]


def sync(conn, records, processor, page_size=100, max_pages=None):
    """A stopped import resumes from its last committed page. Publish membership atomically."""
    if page_size < 1 or (max_pages is not None and max_pages < 1):
        raise ValueError("Page limits must be positive")
    rows = sorted((q["id"], encode(q)) for q in records)
    if len({qid for qid, _ in rows}) != len(rows):
        raise ValueError("Duplicate source IDs")
    digests = [fingerprint(encode([processor.version, payload])) for _, payload in rows]
    snapshot = fingerprint(encode([processor.version, digests]))
    pages = 0
    while True:
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            conn.execute("INSERT OR IGNORE INTO checkpoint VALUES (?,0)", (snapshot,))
            pos = conn.execute("SELECT position FROM checkpoint WHERE snapshot=?", (snapshot,)).fetchone()[0]
            end = min(len(rows), pos + page_size)
            for idx in range(pos, end):
                qid, payload = rows[idx]
                digest = digests[idx]
                if not conn.execute("SELECT 1 FROM revision WHERE digest=?", (digest,)).fetchone():
                    q = json.loads(payload)
                    # Preserve case, punctuation and code whitespace when grouping exact answers.
                    cluster = fingerprint(encode([q["stack"], q["title"].strip(), q["body"], q["sections"]]))
                    conn.execute("INSERT INTO revision VALUES (?,?,?,?,?)",
                                 (digest, qid, payload, cluster, encode(processor.classify(q))))
                conn.execute("INSERT INTO member VALUES (?,?,?)", (snapshot, qid, digest))
            conn.execute("UPDATE checkpoint SET position=? WHERE snapshot=?", (end, snapshot))
            complete = end == len(rows)
            if complete:
                conn.execute("INSERT OR REPLACE INTO current VALUES (1,?)", (snapshot,))
        pages += 1
        if complete or pages == max_pages:
            return dict(snapshot=snapshot, processed=end, total=len(rows), complete=complete)


def decide(conn, digest, reviewer, evidence, approved, *, pending_only=False):
    if not reviewer.strip() or not evidence.strip():
        raise ValueError("Reviewer and validation evidence are required")
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        if not conn.execute("SELECT 1 FROM candidates WHERE digest=?", (digest,)).fetchone():
            raise ValueError("Select a revision from the active snapshot")
        if pending_only and conn.execute("SELECT 1 FROM review WHERE digest=?", (digest,)).fetchone():
            raise ValueError("Another decision already exists for this revision")
        conn.execute("INSERT INTO review(digest, reviewer, evidence, approved) VALUES (?,?,?,?)",
                     (digest, reviewer, evidence, int(approved)))


def gaps(conn, registry):
    counts = {}
    for row in conn.execute("SELECT DISTINCT cluster, concepts FROM published"):
        for domain, term in json.loads(row["concepts"]):
            counts.setdefault((domain, term), set()).add(row["cluster"])
    samples = {}
    for row in conn.execute("""
            SELECT digest, concepts FROM candidates c WHERE NOT EXISTS
            (SELECT 1 FROM review r WHERE r.digest=c.digest) ORDER BY qid"""):
        for domain, term in json.loads(row["concepts"]):
            samples.setdefault((domain, term), row["digest"])
    return sorted((dict(domain=d, concept=t, published=len(counts.get((d, t), ())),
                        review_digest=samples.get((d, t)))
                   for d, terms in registry.domains.items() for t in terms),
                  key=lambda item: item["published"])
