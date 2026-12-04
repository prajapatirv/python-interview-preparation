"""Match curated coverage targets to active candidates and approved canonical answers."""
import json
from pathlib import Path


TARGETS = Path(__file__).with_name("targets.json")


def plan(conn, targets=None):
    targets = json.loads(TARGETS.read_text(encoding="utf8")) if targets is None else targets
    cells = [(target, set(), []) for target in targets]
    for row in conn.execute("""
            SELECT c.*, (SELECT approved FROM review WHERE digest=c.digest ORDER BY id DESC LIMIT 1) decision
            FROM candidates c ORDER BY qid"""):
        q = json.loads(row["payload"])
        concepts = {term for _, term in json.loads(row["concepts"])}
        tags = {tag.casefold() for tag in q["tags"]}
        for target, approved, review in cells:
            if target["concept"] not in concepts:
                continue
            if any(q.get(field) != target[field] for field in ("topic", "stack", "level", "objective")
                   if field in target):
                continue
            if "role" in target and target["role"] not in q["roles"]:
                continue
            if any(target[field].casefold() not in tags for field in ("version", "subtopic") if field in target):
                continue
            if row["decision"] == 1:
                approved.add(row["cluster"])
            elif row["decision"] is None and len(review) < 3:
                review.append(row["digest"])
    return sorted((dict(target=t, published=len(a), candidates=r,
                        action="covered" if a else "review" if r else "commission")
                   for t, a, r in cells), key=lambda cell: (bool(cell["published"]), cell["target"]["priority"]))
