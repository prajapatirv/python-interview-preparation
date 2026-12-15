"""Rebuild manifest.json from the question files and check the deck's invariants.

Run from this folder:  py build_manifest.py
Exit code 1 means a structural problem (duplicate id, missing section, broken relative link).
The module minimums come from the master prompt; the report says how far each module is from them.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# file -> (module name, priority, master-prompt minimum)
MODULES = {
    "25-Rapid-Revision.md": ("Rapid revision (top 25)", "P0", 0),
    "01-P0-Implementation.md": ("P0 implementation drills", "P0", 0),
    "01-Core-Java.md": ("Core Java and OOP", "P0", 35),
    "02-Design-Patterns.md": ("Singleton and design patterns", "P0", 20),
    "03-Collections.md": ("Collections", "P0", 30),
    "04-Multithreading.md": ("Multithreading and concurrency", "P0", 35),
    "05-Exception-Handling.md": ("Exception handling", "P0", 15),
    "06-Modern-Java.md": ("Modern Java", "P0", 30),
    "07-JVM-Performance.md": ("JVM and performance", "P1", 20),
    "08-Spring-Core.md": ("Spring Core", "P0", 35),
    "09-Spring-MVC.md": ("Spring MVC", "P0", 35),
    "10-Spring-Boot.md": ("Spring Boot", "P0", 60),
    "11-Spring-Security.md": ("Spring Security", "P0", 30),
    "12-JPA-Hibernate.md": ("JPA and Hibernate", "P0", 40),
    "13-Microservices-REST.md": ("Microservices and REST", "P0", 35),
    "14-MySQL-SQL.md": ("MySQL and SQL", "P0", 35),
    "15-JUnit-Mockito.md": ("JUnit and Mockito", "P0", 25),
    "16-Technology-Migration.md": ("Technology migration, Gradle, Maven", "P0", 35),
    "17-AWS-Docker-CICD.md": ("AWS, Docker, CI/CD", "P1", 30),
    "18-SonarQube.md": ("SonarQube and code quality", "P1", 15),
    "19-Claude-AI-Engineering.md": ("Claude and AI engineering", "P1", 20),
    "20-Resume-Based-Questions.md": ("Resume and project questions", "P0", 20),
}
SEED_MODULE = {  # the first 29 questions keep the module names the earlier session used
    "25-Rapid-Revision.md": None,
    "01-P0-Implementation.md": None,
}
HEADING = re.compile(r"^### Q(\d+) \[(\w+)\] (.+)$")
QID = re.compile(r"^qid:\s*(\S+)$")
OBJECTIVE = re.compile(r"^objective:\s*(\w+)$")
REQUIRED_LABELS = ("Start here: the concepts", "60-second answer")
TYPE_FROM_OBJECTIVE = {
    "concept": "conceptual", "comparison": "conceptual", "coding": "coding", "design": "scenario",
    "debugging": "debugging", "behavioral": "project",
}


def parse(path: Path) -> list[dict]:
    items, cur = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        if m := HEADING.match(line):
            cur = {"n": int(m.group(1)), "level": m.group(2), "title": m.group(3), "labels": set(), "qid": None,
                   "objective": None}
            items.append(cur)
        elif cur is not None:
            if m := QID.match(line):
                cur["qid"] = m.group(1)
            elif m := OBJECTIVE.match(line):
                cur["objective"] = m.group(1)
            elif line.startswith("**") and line.rstrip().endswith("**"):
                cur["labels"].add(line.strip("*").strip())
    return items


TRACKER_ROW = re.compile(r"^\| \[(vector-java-\d+)\]\([^)]*\) \|(.*)$")


def update_tracker(manifest: list[dict]) -> None:
    """Rewrite the tracker table so every question has a row; rows you already filled in are kept."""
    path = HERE / "27-Interview-Readiness-Tracker.md"
    text = path.read_text(encoding="utf-8").splitlines()
    kept = {m.group(1): m.group(2) for line in text if (m := TRACKER_ROW.match(line))}
    head = [line for line in text if not TRACKER_ROW.match(line)]
    while head and not head[-1].strip():
        head.pop()
    rows = [f"| [{e['id']}](http://127.0.0.1:8100/#/java/q/{e['id']}) |{kept.get(e['id'], ' | | | | |')}" for e in manifest]
    path.write_text("\n".join(head + rows) + "\n", encoding="utf-8")


def main() -> int:
    old = {e["id"]: e for e in json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))} \
        if (HERE / "manifest.json").exists() else {}
    problems, manifest, per_module, seen_ids, seen_numbers = [], [], {}, set(), set()
    for filename, (module, priority, minimum) in MODULES.items():
        path = HERE / filename
        if not path.exists():
            problems.append(f"missing file {filename}")
            continue
        items = parse(path)
        per_module[filename] = len(items)
        for q in items:
            if not q["qid"]:
                problems.append(f"{filename} Q{q['n']}: no qid")
                continue
            if q["qid"] in seen_ids:
                problems.append(f"duplicate qid {q['qid']}")
            if q["n"] in seen_numbers:
                problems.append(f"duplicate question number Q{q['n']} ({filename})")
            seen_ids.add(q["qid"])
            seen_numbers.add(q["n"])
            for label in REQUIRED_LABELS:
                if label not in q["labels"]:
                    problems.append(f"{q['qid']}: missing section '{label}'")
            prev = old.get(q["qid"], {})
            manifest.append({
                "id": q["qid"],
                "number": q["n"],
                "title": q["title"],
                "module": prev.get("module", module),
                "priority": prev.get("priority", priority),
                "difficulty": prev.get("difficulty", q["level"]),
                "type": prev.get("type", TYPE_FROM_OBJECTIVE.get(q["objective"] or "", "conceptual")),
                "status": "authored",
                "file": filename,
                "coach": f"#/java/q/{q['qid']}",
                **({"related": prev["related"]} if "related" in prev else {}),
            })
    # relative links in every markdown file of the deck must resolve
    link = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
    for md in HERE.rglob("*.md"):
        for target in link.findall(md.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("mailto:"):
                continue
            if not (md.parent / target).exists():
                problems.append(f"{md.name}: broken link {target}")
    manifest.sort(key=lambda e: e["number"])
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    update_tracker(manifest)
    total = len(manifest)
    print(f"{total} questions in manifest (master-prompt target: 600)")
    for filename, (module, _, minimum) in MODULES.items():
        got = per_module.get(filename, 0)
        gap = f"  gap {minimum - got}" if minimum and got < minimum else ""
        print(f"  {filename:<34} {got:>4}" + (f" / {minimum}" if minimum else "") + gap)
    for p in problems:
        print("PROBLEM:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
