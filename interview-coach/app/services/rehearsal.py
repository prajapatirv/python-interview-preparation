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


# Bounded technical phrase equivalents. Keep operators and negation for the separate meaning check.
_EQUIVALENTS = (
    (r"\b(?:hash\s*codes?)\b", "hashcode"),
    (r"\b(?:same|identical)\b", "same"),
    (r"\b(?:logg?ed[ -]in|signed[ -]in)\b", "authenticated"),
    (r"\b(?:back[ -]?end|server[ -]side)\b", "server"),
    (r"\b(?:permissions?|access rights?)\b", "permission"),
)
_NEGATIVE = re.compile(r"\b(?:no|not|never|cannot|without|forbidden)\b|n['\u2019]t\b|!=",
                       re.IGNORECASE)

_OPTIONAL = re.compile(r"\b(?:may|might|sometimes|optional)\b", re.I)
_REQUIRED = re.compile(r"\b(?:must|always|requires?|required|necessarily)\b", re.I)


def _meaning_check(reference, excerpt):
    if bool(_NEGATIVE.search(reference)) != bool(_NEGATIVE.search(excerpt)):
        return "One passage uses a negative expression. Check whether both make the same claim."
    if ((_OPTIONAL.search(reference) and _REQUIRED.search(excerpt))
            or (_REQUIRED.search(reference) and _OPTIONAL.search(excerpt))):
        return "Check whether this behavior is possible or required. The passages use different wording."
    return ""


def _words(text):
    text = text.lower()
    for pattern, short in _aliases():
        text = pattern.sub(short, text)
    for pattern, term in _EQUIVALENTS:
        text = re.sub(pattern, term, text)
    # Count each word once, even when the retrieval tokenizer also returns a stem.
    words = {forms[-1] for word in re.findall(r"[a-z0-9][a-z0-9.+#_-]*", text) if (forms := retrieve.tokens(word))}
    return words - {"answer", "question", "example", "because", "use", "using",
                                         "used", "need", "first", "also", "then", "one", "like"}


def _passages(text, *, reference=False):
    # Preserve identifiers such as group.id and split prose independently of Markdown fences.
    prose = re.sub(r"```.*?(?:```|\Z)", " ", text, flags=re.S)
    for line in re.split(r"\n\s*\n|\n(?=\s*(?:[-*] |\d+[.)] ))", prose):
        line = re.sub(r"\s+", " ", line).strip()
        line = re.sub(r"^(?:[-*] |\d+[.)] )", "", line)
        if line.startswith(("|", "#")):
            continue
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9*`])", line):
            if reference and re.match(r"^(?:imagine|suppose|picture)\b", sentence, re.I):
                continue
            if len(_words(sentence)) >= 2:
                yield sentence


def compare(question, answer):
    sections = ("concepts", "answer", "why", "how", "tradeoffs", "monitoring", "spoken")
    checkpoints = list(_passages(bank.section(question, "practice-checkpoints"), reference=True))
    groups = [checkpoints] if checkpoints else [
        list(_passages(bank.section(question, key), reference=True)) for key in sections
    ]
    # Take a point from each authored section before taking a second from any one section.
    if not any(groups):
        groups = [list(_passages(question["body"], reference=True))]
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
    for index, (point, words) in enumerate(zip(points, seen)):
        distinctive = words.difference(*[other for j, other in enumerate(seen) if j != index])
        matches = []
        for excerpt, candidate in candidates:
            overlap = words & candidate
            if checkpoints and distinctive and not distinctive.intersection(overlap):
                continue
            if len(overlap) < 2 or len(overlap) / len(words) < .35:
                continue
            # A polarity mismatch warrants reading both passages. It cannot prove a contradiction.
            caution = _meaning_check(point, excerpt)
            matches.append((len(overlap), caution, excerpt, overlap))
        best = max(matches, key=lambda m: (m[0], bool(m[1])), default=None)
        status = "missing"
        if best:
            status = "check_meaning" if best[1] else "similar"
        feedback.append({"reference": point, "status": status, "excerpt": best[2] if best else "",
                         "reason": best[1] if best else "", "terms": sorted(best[3]) if best else []})
    return {"question_id": question["id"], "points": feedback,
            "follow_up": next(iter(bank.followups(question)), "")}
