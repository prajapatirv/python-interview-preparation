"""Run from interview-coach with python -m app.knowledge."""
import argparse
import json
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

from .. import config
from ..services.library import Library
from . import stackoverflow
from .engine import Registry, connect, decide, gaps, sync
from .evidence import RepositoryEvidence, audit_packet
from .planning import plan
from .pilot import shortlist


def sync_library(conn, path, page_size=100, max_pages=None):
    # Serialize source enumeration too: an older worker must never activate a stale snapshot.
    with closing(sqlite3.connect(str(path) + ".lock", timeout=1)) as lease:
        lease.execute("BEGIN IMMEDIATE")
        lib = Library.load()
        if not lib.stacks or any(not lib.questions(s.id) for s in lib.stacks):
            raise ValueError("Check COACH_ROOT and COACH_SKILLS before synchronizing an empty bank")
        return sync(conn, (q for s in lib.stacks for q in lib.questions(s.id)),
                    Registry(), page_size, max_pages)


def watch(conn, path, interval):
    if interval < 1:
        raise ValueError("Sync interval must be positive")
    delay = 1
    while True:
        try:
            result = sync_library(conn, path)
        except (OSError, sqlite3.OperationalError) as error:
            print(f"Sync failed: {error}. Retry in {delay}s", file=sys.stderr, flush=True)
            time.sleep(delay)
            delay = min(delay * 2, 300)
        else:
            print(json.dumps(result), flush=True)
            delay = 1
            time.sleep(interval)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=config.DATA_DIR / "knowledge.db")
    commands = parser.add_subparsers(dest="action", required=True)
    stackoverflow.configure(commands)
    ingest = commands.add_parser("sync")
    ingest.add_argument("--page-size", type=int, default=100)
    ingest.add_argument("--max-pages", type=int)
    schedule = commands.add_parser("watch")
    schedule.add_argument("--interval", type=int, default=21600, help="Seconds between successful syncs")
    commands.add_parser("coverage")
    commands.add_parser("plan")
    pilot = commands.add_parser("pilot", help="Select distinct questions for pilot review")
    pilot.add_argument("--target", type=int, default=1000)
    pilot.add_argument("--with-evidence", action="store_true", help="Include source links, past reviews and missing metadata")
    queue = commands.add_parser("queue")
    queue.add_argument("--after", default="")
    queue.add_argument("--limit", type=int, default=20, choices=range(1, 101), metavar="1..100")
    detail = commands.add_parser("show")
    detail.add_argument("digest")
    review = commands.add_parser("review")
    review.add_argument("digest")
    review.add_argument("decision", choices=["approve", "reject"])
    review.add_argument("--reviewer", required=True)
    review.add_argument("--evidence", required=True)
    args = parser.parse_args()
    args.db.parent.mkdir(parents=True, exist_ok=True)
    if args.action == "stackoverflow":
        print(json.dumps(stackoverflow.run(args, parser), indent=2))
        return
    with closing(connect(args.db)) as conn:
        if args.action == "sync":
            result = sync_library(conn, args.db, args.page_size, args.max_pages)
        elif args.action == "watch":
            try:
                watch(conn, args.db, args.interval)
            except KeyboardInterrupt:
                return
        elif args.action == "coverage":
            result = gaps(conn, Registry())
        elif args.action == "plan":
            result = plan(conn)
        elif args.action == "pilot":
            result = shortlist(conn, args.target)
            if args.with_evidence:
                result = audit_packet(conn, result, RepositoryEvidence(config.WORKSPACE_ROOT))
        elif args.action == "queue":
            result = [dict(row) for row in conn.execute("""
                SELECT digest, qid, json_extract(payload,'$.title') AS title FROM candidates
                WHERE qid>? AND NOT EXISTS (SELECT 1 FROM review WHERE review.digest=candidates.digest)
                ORDER BY qid LIMIT ?""", (args.after, args.limit))]
        elif args.action == "show":
            row = conn.execute("SELECT payload, concepts, cluster FROM candidates WHERE digest=?",
                               (args.digest,)).fetchone()
            if row is None:
                parser.error("Unknown active digest")
            question = json.loads(row[0])
            result = dict(question=question, concepts=json.loads(row[1]), cluster=row[2],
                          evidence=RepositoryEvidence(config.WORKSPACE_ROOT).inspect(question))
        else:
            decide(conn, args.digest, args.reviewer, args.evidence, args.decision == "approve")
            result = dict(digest=args.digest, decision=args.decision)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
