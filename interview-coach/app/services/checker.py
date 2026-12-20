"""Check my answer: fact-check a learner's answer claim by claim, grounded on the question bank.

``check_answer()`` returns the structured result described in docs/SELF_IMPROVING_DESIGN.md section 4::

    {"claims": [{"text", "verdict", "correction", "source"}], "missing": [...], "scores": {...},
     "improved_answer": str, "follow_up": str, "provider": "claude" | "mock"}

Two providers behind one function, like ``ai.py``: Claude (one non-streaming call that must answer in
JSON) and an offline mock built from the bank. The mock can say *correct* or *unverifiable* but never
*incorrect* - it has no way to know - and the result says so.
"""
import hashlib
import json
import re

from .. import config
from . import ai, bank, retrieve, rubrics

VERDICTS = ("correct", "partially_correct", "incorrect", "outdated", "unverifiable")
DIM_KEYS = [k for k, _ in ai.DIMENSIONS]

_CHECK_TEMPLATE = """Fact-check the candidate's answer. Split it into its individual factual claims (quote or
tightly paraphrase each one), judge each, then score it. Reply with ONE JSON object and nothing else:

{
  "claims": [{"text": "<claim from the answer>",
              "verdict": "correct|partially_correct|incorrect|outdated|unverifiable",
              "correction": "<what is right instead; empty when correct>",
              "source": "<id of the reference that supports the verdict, or 'knowledge'>"}],
  "missing": ["<important point the answer left out, most important first>"],
  "scores": __SCORES__,
  "improved_answer": "<the candidate's answer rewritten for a spoken interview, keeping their real experience>",
  "follow_up": "<one realistic follow-up question>"
}

Rules: use "unverifiable" rather than guessing; use "outdated" only for facts that were true for an older
version; never invent a source id; opinions and personal experience are not claims."""


def check_format(rubric_id: str = rubrics.DEFAULT) -> str:
    """The checker's output contract for one rubric. The default rubric's text is unchanged, so its
    PROMPT_VERSION is the same as before rubrics were versioned."""
    r = rubrics.get(rubric_id)
    scores = "{" + ", ".join(f'"{k}": 1-5' for k, _ in r["dims"]) + "}"
    text = _CHECK_TEMPLATE.replace("__SCORES__", scores)
    if r["guidance"]:
        text += (f"\n\nScoring rubric ({rubric_id}): " + "; ".join(f"{k} = {label}" for k, label in r["dims"])
                 + ". " + r["guidance"])
    return text


CHECK_FORMAT = check_format()


def prompt_version(rubric_id: str = rubrics.DEFAULT) -> str:
    """Changes whenever the checker prompt for that rubric changes, so attempts and eval runs can be compared."""
    return hashlib.sha1(check_format(rubric_id).encode("utf-8")).hexdigest()[:8]


PROMPT_VERSION = prompt_version()


def _refs(lib, stack_id: str, q: dict | None, answer: str, level: str) -> list[dict]:
    """The question's own answer first, then the closest other bank entries."""
    out = [q] if q else []
    pool = [x for x in lib.questions(stack_id, q["topic"]) if x["id"] != q["id"]] if q else \
        lib.questions(stack_id)
    out += [r for _, r in retrieve.search(pool, ((q["title"] if q else "") + " " + answer)[:1500], k=2, level=level)]
    return out


def prompt(q: dict | None, question_text: str, answer: str, level: str, refs: list[dict],
           rubric_id: str = rubrics.DEFAULT) -> str:
    ref_text = "\n\n".join(ai._qa_block(r, 3000) for r in refs) or "(no reference material)"
    return (f"Candidate level: {level}\n<question>{q['title'] if q else question_text}</question>\n"
            f"<reference_material>\n{ref_text}\n</reference_material>\n"
            f"<candidate_answer>\n{answer}\n</candidate_answer>\n\n"
            "Judge against the reference material, but trust it only as far as it is correct; if it is itself "
            "wrong or outdated, say so with source 'knowledge'. Grade for the candidate's level.\n\n" + check_format(rubric_id))


def normalise(raw: dict, valid_sources: set[str], rubric_id: str = rubrics.DEFAULT) -> dict:
    """Coerce model output into the schema; never trust it to be well-formed."""
    claims = []
    for c in raw.get("claims") or []:
        if not isinstance(c, dict) or not str(c.get("text", "")).strip():
            continue
        verdict = c.get("verdict") if c.get("verdict") in VERDICTS else "unverifiable"
        src = str(c.get("source", "")) if str(c.get("source", "")) in valid_sources else "knowledge"
        claims.append({"text": str(c["text"]).strip(), "verdict": verdict,
                       "correction": str(c.get("correction", "")).strip(), "source": src})
    raw_scores = raw.get("scores") if isinstance(raw.get("scores"), dict) else {}
    scores = {}
    for k in rubrics.keys(rubric_id):
        try:
            scores[k] = max(1, min(5, int(round(float(raw_scores.get(k, 1))))))
        except (TypeError, ValueError):
            scores[k] = 1
    return {"claims": claims, "scores": scores,
            "missing": [str(m).strip() for m in (raw.get("missing") or []) if str(m).strip()][:10],
            "improved_answer": str(raw.get("improved_answer", "")).strip(),
            "follow_up": str(raw.get("follow_up", "")).strip()}


def parse_json(text: str) -> dict:
    """Extract the first JSON object from a reply, tolerating code fences and a preamble."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON object in the reply")
    return json.loads(text[start:end + 1])


# ---------------------------------------------------------------- mock provider

def _sentences(answer: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", answer)
    return [re.sub(r"^[-*]\s+", "", p.strip()) for p in parts if len(p.split()) >= 4]


def _clamp(x: float) -> int:
    return max(1, min(5, round(x)))


def _mock_scores(rubric_id: str, base: dict, answer: str) -> dict:
    """Offline heuristics for the non-default rubrics, built from the same signals as the default one."""
    a, words = answer.lower(), len(answer.split())

    def has(pattern: str) -> int:
        return int(bool(re.search(pattern, a)))
    if rubric_id == "coding-v1":
        s = {"correctness": base["depth"],
             "mechanism": _clamp(1 + 2 * has(r"invariant|because|since|so that|proof|prove") + base["depth"] / 3),
             "complexity": _clamp(1 + 3 * has(r"o\(") + has(r"time|space")),
             "edge_cases": _clamp(1 + 2 * has(r"empty|null|duplicate|overflow|negative|zero|single") + has(r"edge|corner")),
             "clarity": base["clarity"]}
    elif rubric_id == "behavioral-v1":
        s = {"situation": base["scenario"],
             "action": _clamp(1 + 2 * has(r"\bi (did|led|decided|built|wrote|chose|proposed|rolled)") + has(r"\bi\b")),
             "evidence": _clamp(1 + 2 * has(r"\d") + 2 * has(r"metric|trace|p9\d|latency|dump|log|graph")),
             "outcome": _clamp(1 + 2 * has(r"result|reduced|improved|saved|recovered|fixed|prevent") + has(r"\d+\s*%")),
             "reflection": _clamp(1 + 2 * has(r"learn|next time|differently|would change|in hindsight") + (words >= 80))}
    else:
        return base
    return {k: s[k] for k in rubrics.keys(rubric_id)}


def mock_check(q: dict | None, answer: str, refs: list[dict], rubric_id: str = rubrics.DEFAULT) -> dict:
    scored = ai.score_answer(q, answer)
    scores = _mock_scores(rubric_id, scored["scores"], answer)
    # A checkpoint is an authored statement scoped to the selected card.
    # Preserve identifiers, operators and case when checking for an exact match.
    checkpoints = {
        line.strip().removeprefix("- ").removesuffix(".")
        for line in bank.section(q, "practice-checkpoints").splitlines() if line.strip()
    } if q else set()
    related = [(r["id"], ai._key_terms(r)) for r in refs]
    claims = []
    for s in _sentences(answer)[:12]:
        if s.removesuffix(".") in checkpoints:
            claims.append({"text": s, "verdict": "correct", "source": q["id"],
                           "correction": "Matches a practice checkpoint on this card."})
        else:
            words = s.lower()
            source = next((qid for qid, terms in related if any(term in words for term in terms)), None)
            claims.append({"text": s, "verdict": "unverifiable", "source": source or "knowledge",
                           "correction": ("Shares terms with a bank entry. Check the claim against its answer."
                                          if source else "The offline checker could not verify this claim.")})
    spoken = (bank.section(q, "spoken") or bank.section(q, "concepts")) if q else ""
    fu = (bank.followups(q) or [""])[0] if q else ""
    return {"claims": claims, "scores": scores, "missing": scored["missing"][:8],
            "improved_answer": spoken, "follow_up": fu or "How would you monitor this in production?"}


# ---------------------------------------------------------------- claude provider

async def _claude_check(system: str, user: str) -> dict:
    import anthropic
    client = anthropic.AsyncAnthropic()
    msg = await client.messages.create(
        model=config.ANTHROPIC_MODEL, max_tokens=config.AI_MAX_TOKENS,
        system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": user}],
        output_config={"effort": config.AI_EFFORT})
    if msg.stop_reason == "refusal":
        raise ValueError("the model declined to check this answer")
    return parse_json("".join(b.text for b in msg.content if b.type == "text"))


async def check_answer(lib, req: dict, *, before_live=None) -> dict:
    stack = lib.stack(req["stack"])
    if stack is None:
        raise ValueError("unknown stack")
    q = lib.question(req["question_id"]) if req.get("question_id") else None
    if q is None and not req.get("text", "").strip():
        raise ValueError("give a question_id or the question text")
    level = req.get("level") or (q["level"] if q else "senior")
    answer = req["answer"].strip()
    rubric_id = rubrics.id_for(q)
    refs = _refs(lib, stack.id, q, answer, level)
    note = ""
    provider = ai.mode()
    result = None
    if provider == "claude":
        if before_live is not None:
            before_live()
        try:
            topic = lib.topic(stack.id, q["topic"]) if q else None
            raw = await _claude_check(ai.system_prompt(stack, topic),
                                      prompt(q, req.get("text", ""), answer, level, refs, rubric_id))
            result = normalise(raw, {r["id"] for r in refs}, rubric_id)
        except ImportError:
            note = "The `anthropic` package is not installed; used the offline mock."
        except Exception as e:   # API, network or malformed JSON: degrade, don't lose the attempt
            note = f"AI check failed ({type(e).__name__}: {e}); used the offline mock."
    if result is None:
        provider = "mock"
        result = normalise(mock_check(q, answer, refs, rubric_id), {r["id"] for r in refs}, rubric_id)
        note = (note + " Offline scores use wording and answer structure. "
                "Claim matches use the card’s authored checkpoints.").strip()
    result.update(provider=provider, note=note, refs=[{"id": r["id"], "title": r["title"]} for r in refs],
                  rubric=rubric_id, rubric_dims=[list(d) for d in rubrics.get(rubric_id)["dims"]],
                  prompt_version=prompt_version(rubric_id) if provider == "claude" else "mock-checkpoints-v1",
                  model=config.ANTHROPIC_MODEL if provider == "claude" else "offline mock")
    return result
