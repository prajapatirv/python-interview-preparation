"""Versioned scoring rubrics for the answer checker.

Every rubric scores 1-5 per dimension, and an attempt's total is the plain mean, so totals from
different rubrics sit on the same scale. They are not the same *measure*, though: compare scores
within one rubric id. An attempt records the id of the rubric it was scored with (``check["rubric"]``);
attempts stored before rubrics were versioned have no such key and read as ``coach-v1``.

``gate`` maps the two checks the submission gate makes ("depth", "tradeoffs") onto each rubric's own
dimension keys. Change a rubric by adding a new id, never by editing a published one.
"""

DEFAULT = "coach-v1"

RUBRICS = {
    "coach-v1": {
        "title": "Scenario coach",
        "dims": [("scenario", "Scenario & context"), ("depth", "Technical depth"),
                 ("tradeoffs", "Trade-offs & failure modes"), ("monitoring", "Monitoring & operations"),
                 ("clarity", "Clarity & structure")],
        "gate": {"depth": "depth", "tradeoffs": "tradeoffs"},
        "guidance": "",
    },
    "coding-v1": {
        "title": "Coding and algorithms",
        "dims": [("correctness", "Correctness"), ("mechanism", "Approach & invariant"),
                 ("complexity", "Time and space complexity"), ("edge_cases", "Edge cases & overflow"),
                 ("clarity", "Clarity & structure")],
        "gate": {"depth": "mechanism", "tradeoffs": "complexity"},
        "guidance": ("Score correctness against the reference answer, the invariant or argument for why the approach "
                     "works, whether time and space are stated and right, and whether duplicates, empty input, "
                     "negative values and arithmetic overflow are handled. Do not ask for monitoring."),
    },
    "behavioral-v1": {
        "title": "Project and incident discussion",
        "dims": [("situation", "Situation & stakes"), ("action", "Own actions"), ("evidence", "Evidence & numbers"),
                 ("outcome", "Outcome & prevention"), ("reflection", "Reflection")],
        "gate": {"depth": "evidence", "tradeoffs": "reflection"},
        "guidance": ("The candidate supplies their own experience; the reference answer is a rehearsal pattern, so "
                     "never mark real experience wrong for differing from it. Score only what the candidate states: "
                     "the situation, what they personally did, the measurements they cite, the result and the "
                     "permanent fix, and what they would change. Report missing evidence, not personality."),
    },
}

_BY_OBJECTIVE = {"coding": "coding-v1", "behavioral": "behavioral-v1"}


def get(rubric_id: str | None) -> dict:
    """A rubric by id; unknown or missing ids (old attempts) fall back to the default."""
    return RUBRICS.get(rubric_id or DEFAULT, RUBRICS[DEFAULT])


def id_for(q: dict | None) -> str:
    """The rubric a question is scored with, chosen by its ``objective`` metadata."""
    return _BY_OBJECTIVE.get((q or {}).get("objective", ""), DEFAULT)


def attempt_rubric(check: dict) -> str:
    rid = check.get("rubric")
    return rid if rid in RUBRICS else DEFAULT


def keys(rubric_id: str | None) -> list[str]:
    return [k for k, _ in get(rubric_id)["dims"]]


def gate_scores(check: dict) -> dict:
    """The attempt's scores under the gate's two names, whichever rubric produced them."""
    mapping = get(attempt_rubric(check))["gate"]
    scores = check.get("scores", {})
    return {name: scores.get(key, 0) for name, key in mapping.items()}
