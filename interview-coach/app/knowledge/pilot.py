"""Build a reproducible local review queue for the pilot."""
import json
from collections import defaultdict, deque

from .planning import plan


def shortlist(conn, limit=1000):
    if limit < 1:
        raise ValueError("Pilot size must be positive")
    # Keep the active membership, target plan and review decisions in one read snapshot.
    with conn:
        conn.execute("BEGIN")
        snapshot = conn.execute("SELECT snapshot FROM current").fetchone()
        cells = plan(conn)
        rows = conn.execute("""
            SELECT c.cluster, c.digest, c.qid, c.payload FROM candidates c
            WHERE NOT EXISTS (SELECT 1 FROM review r WHERE r.digest=c.digest)
              AND c.cluster NOT IN (SELECT cluster FROM published)
            ORDER BY c.qid""").fetchall()
        published = conn.execute("SELECT count(DISTINCT cluster) FROM published").fetchone()[0]

    by_digest = {}
    groups = defaultdict(deque)
    for row in rows:
        q = json.loads(row["payload"])
        item = dict(digest=row["digest"], cluster=row["cluster"], qid=row["qid"],
                    title=q["title"], source=q.get("source"), stack=q["stack"],
                    topic=q["topic"], level=q["level"], roles=q["roles"], objective=q["objective"])
        by_digest[item["digest"]] = item
        groups[q["stack"], q["topic"], q["level"]].append(item)

    items = []
    seen = set()
    remaining = max(0, limit - published)

    def add(item, reason):
        if len(items) < remaining and item["cluster"] not in seen:
            items.append(dict(item, reason=reason))
            seen.add(item["cluster"])
            return True
        return False

    for cell in cells:
        if cell["action"] == "review":
            for digest in cell["candidates"]:
                if digest in by_digest and add(by_digest[digest], cell["target"]["concept"]):
                    break

    # Rotate stacks first so the stack with more configured topics cannot dominate the packet.
    by_stack = defaultdict(deque)
    for key in sorted(groups):
        by_stack[key[0]].append(groups[key])
    stacks = deque(by_stack.values())
    while stacks and len(items) < remaining:
        topics = stacks.popleft()
        selected = False
        while topics and not selected:
            group = topics.popleft()
            while group and not selected:
                selected = add(group.popleft(), "stack, topic and experience rotation")
            if group:
                topics.append(group)
        if topics:
            stacks.append(topics)
    return dict(snapshot=snapshot[0] if snapshot else None, target=limit, published=published,
                selected=len(items), shortfall=remaining - len(items), items=items)
