"""Local practice feedback grounded exclusively in the selected question."""
import json
import re
from functools import lru_cache

from .. import config
from . import bank, retrieve


@lru_cache(maxsize=1)
def _aliases():
    terms = json.loads((config.STATIC_DIR / "learning-terms.json").read_text(encoding="utf-8"))
    return [(re.compile(r"\b" + r"[\s-]+".join(map(re.escape, term["name"].lower().split())) + r"\b"),
             term["term"].lower()) for term in terms]


def _words(text):
    text = text.lower()
    for pattern, short in _aliases():
        text = pattern.sub(short, text)
    # Count each word once, even when the retrieval tokenizer also returns a stem.
    words = {forms[-1] for word in re.findall(r"[a-z0-9][a-z0-9.+#_-]*", text) if (forms := retrieve.tokens(word))}
    return words - {"answer", "question", "example", "because", "use", "using",
                                         "used", "need", "first", "also", "then", "one", "like"}


def _passages(text):
    # Preserve identifiers such as group.id and split prose independently of Markdown fences.
    prose = re.sub(r"```.*?(?:```|\Z)", " ", text, flags=re.S)
    for line in re.split(r"\n\s*\n|\n(?=\s*(?:[-*] |\d+[.)] ))", prose):
        line = re.sub(r"\s+", " ", line).strip()
        line = re.sub(r"^(?:[-*] |\d+[.)] )", "", line)
        if line.startswith(("|", "#")):
            continue
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9*`])", line):
            if len(_words(sentence)) >= 2:
                yield sentence


def compare(question, answer):
    sections = ("concepts", "answer", "tradeoffs", "monitoring", "spoken")
    groups = [list(_passages(bank.section(question, key))) for key in sections]
    # Take a point from each authored section before taking a second from any one section.
    if not any(groups):
        groups = [list(_passages(question["body"]))]
    points = []
    seen = []
    for i in range(max(map(len, groups), default=0)):
        for group in groups:
            if i >= len(group):
                continue
            words = _words(group[i])
            if any(len(words & old) / len(words | old) >= .75 for old in seen):
                continue
            points.append(group[i])
            seen.append(words)
            if len(points) == 5:
                break
        if len(points) == 5:
            break
    responses = list(_passages(answer))
    if not responses and answer.strip():
        responses = [answer.strip()]
    candidates = [(text, _words(text)) for text in responses]
    feedback = []
    for point, words in zip(points, seen):
        matches = [(words & candidate, text) for text, candidate in candidates]
        overlap, excerpt = max(matches, key=lambda pair: len(pair[0]), default=(set(), ""))
        discussed = len(overlap) >= 2 and len(overlap) / len(words) >= .35
        feedback.append({"reference": point, "excerpt": excerpt if discussed else "",
                         "terms": sorted(overlap) if discussed else []})
    return {"question_id": question["id"], "points": feedback,
            "follow_up": next(iter(bank.followups(question)), "")}
