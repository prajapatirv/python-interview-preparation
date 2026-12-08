"""Parses every question format in the content repos into structured questions.

Heading-based formats (``parse_questions``) — a question runs until the next heading of the same or a
higher level:

- **scenario banks** ``### Q<n> [level] text`` + ``tags:`` line + ``**Section**`` labels
  (``*/interview-scenarios/*.md``).
- **crib sheets** ``### Q<n> [basic|intermediate|advanced|design] text`` (``java-interview-prep/topics``).
- **deep dives** ``### Q<n>. text`` under "Interview questions and full answers" (both repos' ``deep_dive``).
- **guides** ``## Q<n>. text`` / ``## A<n>. text`` under ``# Section`` headings (the Java Q&A guides);
  the parent heading is kept as ``section`` so the library can classify the question into a topic.

Bullet-based format (``parse_index``): the Python ``QUESTION_INDEX.md``
(``- **Q:** question`` / ``**A:** answer`` under ``### NN — Folder`` headings).
"""
import hashlib
import re
from pathlib import Path

LEVELS = ["fresher", "mid", "senior", "architect"]
LEVEL_ALIASES = {"basic": "fresher", "intermediate": "mid", "advanced": "senior", "design": "architect",
                 "junior": "fresher", "lead": "architect", "staff": "architect"}

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
# "Q12 [senior] text", "Q12. text", "A3. text" - a capital letter, digits, then [level] or "." or ":"
Q_RE = re.compile(r"^([A-Z])(\d+)(?:\s*\[([\w-]+)\]|[.:])\s*(.+)$")
INDEX_Q_RE = re.compile(r"^\s*-\s+\*\*Q:\*\*\s*(.*)$")
INDEX_A_RE = re.compile(r"^\s*\*\*A:\*\*\s*(.*)$")
SECTION_RE = re.compile(r"^\*\*([^*]+?)\*\*\s*(?:\(.*\))?\s*$")
TAGS_RE = re.compile(r"^tags:\s*(.*)$", re.I)
# optional pinned id ("qid: kafka-lag-spike"): keeps browser progress when the question is retitled
QID_RE = re.compile(r"^qid:\s*([a-z0-9][a-z0-9-]{2,63})\s*$")
# optional learning-task metadata, separate from ``kind`` (which says what *file format* a question came from):
#   objective: coding        what the learner is asked to do; picks the scoring rubric (see rubrics.py)
#   roles: backend, lead     who the question is for; informational, used for filtering
OBJECTIVE_RE = re.compile(r"^objective:\s*(\w+)\s*$", re.I)
ROLES_RE = re.compile(r"^roles:\s*(.*)$", re.I)
OBJECTIVES = ("concept", "comparison", "coding", "design", "debugging", "behavioral")

# Canonical keys for the scenario sections, matched on a prefix of the label.
SECTION_KEYS = [
    ("start here", "concepts"), ("the concepts", "concepts"),
    ("the live scenario", "scenario"), ("what the interviewer", "probe"), ("how i answer", "answer"),
    ("trade-offs", "tradeoffs"), ("how i'd monitor", "monitoring"), ("how i would monitor", "monitoring"),
    ("numbers i quote", "numbers"), ("follow-ups", "followups"), ("60-second", "spoken"),
    ("minimal config", "config"), ("another strong answer", "alternative"),
]


def normalise_level(raw: str | None, default: str = "mid") -> str:
    raw = (raw or "").lower()
    return raw if raw in LEVELS else LEVEL_ALIASES.get(raw, default)


def stable_id(*parts: str) -> str:
    """Short id that survives re-ordering a file (progress in the browser is keyed on it)."""
    return hashlib.sha1("\u0000".join(parts).encode("utf-8")).hexdigest()[:12]


def section_key(label: str) -> str:
    low = label.lower().strip()
    for prefix, key in SECTION_KEYS:
        if low.startswith(prefix):
            return key
    return re.sub(r"[^a-z0-9]+", "-", low).strip("-") or "notes"


def parse_front_matter(text: str) -> tuple[dict, str]:
    """``---``-fenced ``key: value`` lines. Comma lists stay strings; callers split what they need."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end < 0:
        return {}, text
    meta = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, text[end + 4:].lstrip("\n")


def split_list(value: str) -> list[str]:
    return [v.strip() for v in (value or "").split(",") if v.strip()]


def parse_questions(text: str) -> tuple[dict, str, list[dict]]:
    """Returns (front matter, intro markdown, questions). Each question:
    ``{num, label, level (None if the source has none), title, section, tags, sections, body}``.
    ``sections`` holds the ``**Label**`` blocks of scenario answers and is empty for free-form answers."""
    meta, body = parse_front_matter(text)
    intro, questions, cur = [], [], None
    parents: dict[int, str] = {}                  # heading depth -> text, for the "section" context
    in_fence = False
    for line in body.split("\n"):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        h = None if in_fence else HEADING_RE.match(line)
        if h:
            depth, htext = len(h.group(1)), h.group(2)
            m = Q_RE.match(htext)
            if m:
                cur = {"num": int(m.group(2)), "label": m.group(1) + m.group(2),
                       "level": normalise_level(m.group(3)) if m.group(3) else None,
                       "title": m.group(4).strip(), "depth": depth,
                       "section": next((parents[d] for d in range(depth - 1, 0, -1) if d in parents), ""),
                       "tags": [], "lines": []}
                questions.append(cur)
                continue
            parents = {d: t for d, t in parents.items() if d < depth}
            parents[depth] = htext
            if cur is not None and depth <= cur["depth"]:
                cur = None                            # a sibling/parent heading ends the question
        if cur is None:
            if not questions:
                intro.append(line)
        else:
            cur["lines"].append(line)
    for q in questions:
        _finish(q)
    return meta, "\n".join(intro).strip(), questions


def parse_index(text: str) -> list[dict]:
    """The bullet format of the Python QUESTION_INDEX.md. ``group`` is the nearest ``###`` heading."""
    out, cur, group, mode = [], None, "", None
    for line in text.replace("\r\n", "\n").split("\n"):
        h = HEADING_RE.match(line)
        if h:
            group, cur = h.group(2), None
            continue
        if m := INDEX_Q_RE.match(line):
            cur = {"num": len(out) + 1, "label": f"Q{len(out) + 1}", "level": None, "title": m.group(1).strip(),
                   "section": group, "tags": [], "sections": [], "answer": []}
            out.append(cur)
            mode = "q"
            continue
        if cur is None:
            continue
        if m := INDEX_A_RE.match(line):
            mode = "a"
            cur["answer"].append(m.group(1))
        elif mode == "q" and (m := OBJECTIVE_RE.match(line.strip())) and m.group(1).lower() in OBJECTIVES:
            cur["objective"] = m.group(1).lower()
        elif mode == "q" and (m := ROLES_RE.match(line.strip())):
            cur["roles"] = [role.strip().lower() for role in m.group(1).split(",") if role.strip()]
        elif line == "---":
            cur, mode = None, None
        elif line.startswith("**") or not line.strip():
            cur, mode = (None, None) if line.startswith("**") else (cur, mode)
        elif mode == "q":
            cur["title"] += " " + line.strip()
        else:
            cur["answer"].append(line.strip())
    for q in out:
        lines = q.pop("answer")
        q["body"] = "\n".join(lines).strip()
        if "**Start here: the concepts**" in lines:
            start = lines.index("**Start here: the concepts**")
            q["sections"] = _sections(lines[start:])
            q["sections"].append({"key": "answer", "label": "Answer", "md": "\n".join(lines[:start]).strip()})
    return out


CODE_LINK_RE = re.compile(r"\[([\w.\-]+):(\d+)\]\(([\w./\-]+)#L(\d+)\)")


def code_excerpts(body: str, base: Path, max_lines: int = 14) -> str:
    """The code an index answer links to (``→ [file.py:42](folder/file.py#L42)``), as fenced Markdown.

    Each excerpt starts at the linked line and runs to the next blank line (at most ``max_lines``), so
    the learner sees the demonstrating code without opening the file or asking the AI."""
    parts, seen = [], set()
    for _, _, target, anchor in CODE_LINK_RE.findall(body):
        path = (base / target).resolve()
        if (target, anchor) in seen or base.resolve() not in path.parents or not path.is_file():
            continue
        seen.add((target, anchor))
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        block = []
        for line in lines[int(anchor) - 1:int(anchor) - 1 + max_lines]:
            if block and not line.strip():
                break
            block.append(line)
        if any(x.strip() for x in block):
            parts.append(f"`{target}` line {anchor}\n\n```python\n" + "\n".join(block) + "\n```")
    return "\n\n".join(parts)


def _finish(q: dict) -> None:
    q.pop("depth", None)
    lines = q.pop("lines")
    while lines and not lines[0].strip():
        lines.pop(0)
    # ``tags:``, ``qid:``, ``objective:`` and ``roles:`` may follow the heading in any order
    while lines:
        if t := TAGS_RE.match(lines[0]):
            q["tags"] = [s.strip().lower() for s in t.group(1).split(",") if s.strip()]
        elif m := QID_RE.match(lines[0]):
            q["qid"] = m.group(1)
        elif (m := OBJECTIVE_RE.match(lines[0])) and m.group(1).lower() in OBJECTIVES:
            q["objective"] = m.group(1).lower()
        elif m := ROLES_RE.match(lines[0]):
            q["roles"] = [s.strip().lower() for s in m.group(1).split(",") if s.strip()]
        else:
            break
        lines.pop(0)
    # a trailing horizontal rule belongs to the file layout, not the answer
    while lines and lines[-1].strip() in ("", "---"):
        lines.pop()
    q["body"] = "\n".join(lines).strip()
    q["sections"] = _sections(lines)


def _sections(lines: list[str]) -> list[dict]:
    sections, cur, in_fence = [], None, False
    for line in lines:
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        m = None if in_fence else SECTION_RE.match(line)
        if m:
            cur = {"key": section_key(m.group(1)), "label": m.group(1).strip(), "lines": []}
            sections.append(cur)
        elif cur is not None:
            cur["lines"].append(line)
    for s in sections:
        s["md"] = "\n".join(s.pop("lines")).strip()
    return sections


def section(q: dict, key: str) -> str:
    return next((s["md"] for s in q.get("sections", []) if s["key"] == key), "")


def guide_sections(body: str) -> list[dict]:
    """Expose the guide's authored opening, including details before its first section heading."""
    introduction, _, rest = body.removeprefix("**Simple answer:** ").partition("\n\n")
    lines = ["**Start here: the concepts**", introduction]
    if rest.strip():
        lines.extend(["**How I answer it**", *rest.splitlines()])
    return [s for s in _sections(lines) if s["md"]]


ALT_LABEL_RE = re.compile(r"^another strong answer\s*\((.*)\)\s*$", re.I)


def alternatives(q: dict) -> list[dict]:
    """Approved alternative answers: ``**Another strong answer (<angle>)**`` blocks -> [{angle, md}]."""
    out = []
    for s in q.get("sections", []):
        if s["key"] == "alternative":
            m = ALT_LABEL_RE.match(s["label"])
            out.append({"angle": (m.group(1) if m else "").strip(), "md": s["md"]})
    return out


def render_alternative(angle: str, body: str) -> str:
    angle = re.sub(r"[()*\n]+", " ", angle).strip() or "alternative"
    return f"**Another strong answer ({angle})**\n{body.strip()}\n"


def insert_into_question(text: str, label: str, title: str, block: str) -> str:
    """Appends ``block`` at the end of question ``label``/``title`` in a bank file: before the next heading of
    the same or a higher level and ahead of any trailing horizontal rule. Raises ValueError if not found."""
    lines = text.replace("\r\n", "\n").split("\n")
    start = depth = None
    end = len(lines)
    in_fence = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        h = None if in_fence else HEADING_RE.match(line)
        if not h:
            continue
        if start is None:
            m = Q_RE.match(h.group(2))
            if m and m.group(1) + m.group(2) == label and m.group(4).strip() == title:
                start, depth = i, len(h.group(1))
        elif len(h.group(1)) <= depth:
            end = i
            break
    if start is None:
        raise ValueError("question not found in its source file")
    while end > start + 1 and lines[end - 1].strip() in ("", "---"):
        end -= 1
    tail = lines[end:]
    if tail and tail[0].strip() != "":
        tail = [""] + tail                       # keep a blank line before the next heading or rule
    return "\n".join(lines[:end] + ["", *block.rstrip("\n").split("\n")] + tail)


def followups(q: dict) -> list[str]:
    """The interviewer follow-up questions listed in a scenario answer (``- *question* -> answer``)."""
    out = []
    for line in section(q, "followups").splitlines():
        m = re.match(r"^\s*[-*]\s+\*(.+?)\*", line)
        if m:
            out.append(m.group(1).strip())
    return out


def render_question(num: int, level: str, title: str, body: str, tags: list[str]) -> str:
    """Markdown for one question in bank format (used when saving a generated question)."""
    head = f"### Q{num} [{level}] {title.strip()}\n"
    if tags:
        head += "tags: " + ", ".join(tags) + "\n"
    return head + "\n" + body.strip() + "\n"
