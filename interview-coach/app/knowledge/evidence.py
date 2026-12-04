"""Collect pointers a reviewer can inspect without fetching URLs or executing snippets."""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit


class RepositoryEvidence:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.children = defaultdict(list)
        self.batches = defaultdict(list)
        source_map = self.root / "java/InterviewTopic/Product_Java_Backend_Source_Map.csv"
        if source_map.is_file():
            with source_map.open(encoding="utf-8-sig", newline="") as stream:
                for row in csv.DictReader(stream):
                    self.children[row["coach_parent_id"]].append({
                        "child": row["source_child"], "status": row["review_status"],
                        "example": row["example_ref"], "file": row["answer_file"],
                        "label": row["answer_label"],
                    })
        reviewed = self.root / "interview-coach/scripts/answer_map/reviewed"
        for batch in sorted(reviewed.glob("batch*.json")):
            for qid in json.loads(batch.read_text(encoding="utf8")):
                self.batches[qid].append(batch.stem)

    def local_file(self, base, name):
        try:
            path = (base / name).resolve()
            if path.is_relative_to(self.root) and path.is_file():
                return path
        except (ValueError, OSError, RuntimeError):
            pass
        return None

    def inspect(self, q):
        source = self.local_file(self.root, q.get("source", ""))
        links = []
        fenced = False
        for line in q["body"].splitlines():
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif not fenced:
                links.extend(re.findall(r"\[[^\]]+\]\(([^\s)]+)\)", line))
        references = []
        for target in dict.fromkeys(links):
            try:
                uri = urlsplit(target)
            except ValueError:
                references.append(dict(target=target, status="invalid"))
                continue
            if uri.scheme in ("http", "https") and uri.hostname:
                status = "external-unchecked"
            elif uri.scheme or uri.netloc:
                status = "unsupported"
            elif source and (not uri.path or self.local_file(source.parent, unquote(uri.path))):
                status = "local-file-present"
            else:
                status = "local-file-missing"
            references.append(dict(target=target, status=status))

        children = [dict(child=c["child"], status=c["status"], example=c["example"],
                         example_present=bool(c["example"] and self.local_file(self.root, c["example"])))
                    for c in self.children.get(q["id"], ())
                    if c["file"] == q.get("source") and c["label"] == q.get("label")]
        missing = [key for key in ("roles", "objective") if not q.get(key)]
        if not source:
            missing.append("source file")
        linked_source = any(r["status"] in ("external-unchecked", "local-file-present") for r in references)
        if not linked_source and not any(c["example_present"] for c in children):
            missing.append("supporting reference")
        return dict(source_present=bool(source), references=references, mapped_children=children,
                    historical_batches=self.batches.get(q["id"], []), missing=missing)


def audit_packet(conn, packet, evidence):
    missing = Counter()
    items = []
    for candidate in packet["items"]:
        row = conn.execute("SELECT payload FROM revision WHERE digest=?", (candidate["digest"],)).fetchone()
        result = evidence.inspect(json.loads(row[0]))
        missing.update(result["missing"])
        items.append({**candidate, "evidence": result})
    return {**packet, "items": items, "missing_counts": dict(missing)}
