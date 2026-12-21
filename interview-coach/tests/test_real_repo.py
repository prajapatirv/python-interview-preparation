"""Canaries against the real content repos (skipped if they are absent).

These are the tests that catch a question source silently dropping out of the coach — the
"nothing forgotten" guarantee. When content is added on purpose, update the numbers here.
"""
import json
import re
from pathlib import Path

import pytest

from app import config
from app.services import bank, tracks
from app.services.library import Library

pytestmark = pytest.mark.skipif(not (config.WORKSPACE_ROOT / "java" / "java-interview-prep").is_dir(),
                                reason="real content repos not present")


@pytest.fixture(scope="module")
def lib():
    return Library.load()


def test_every_question_source_is_wired_in(lib):
    for s in lib.coverage()["stacks"]:
        assert s["unreferenced"] == [], f"{s['stack']}: question files not wired into any skill: {s['unreferenced']}"


def test_existing_banks_load_completely(lib):
    by_kind = {s["stack"]: s["by_kind"] for s in lib.coverage()["stacks"]}
    assert by_kind["java"]["crib"] == 473            # every Q in java-interview-prep/topics/*.md
    assert by_kind["java"]["guide"] >= 240           # the QA guide, round questions, docx supplement
    assert by_kind["java"]["deepdive"] >= 441          # incl. company-chase-travel/brush-up (120)
    assert by_kind["java"]["scenario"] >= 988          # all banks incl. profile pack 70-78, company packs 80-87, target companies 90-94, reported pack
    assert by_kind["python"]["deepdive"] >= 380
    assert by_kind["python"]["index"] >= 300


def test_every_java_card_has_an_offline_concept(lib):
    for question in lib.questions("java"):
        opening = bank.section(question, "concepts")
        assert opening.strip(), question["id"]
        assert opening.count("```") % 2 == 0, question["id"]


def test_genai_path_resolves_original_cards_and_covers_all_topic_packs(lib):
    stages = lib.genai_path()
    questions = [q for stage in stages for q in stage["questions"]]
    ids = {q["id"] for q in questions}
    manifest = Path(__file__).resolve().parents[1] / "app/services/genai_path.json"
    expected = [qid for stage in json.loads(manifest.read_text()) for qid in stage["ids"]]
    assert [q["id"] for stage in stages[:-1] for q in stage["questions"]] == expected
    assert len(ids) == len(questions)
    assert len(stages) == 8
    pipeline = {q["id"] for s in lib.stacks for q in lib.questions(s.id) if "coach-claude-pipeline" in q["tags"]}
    assert len(pipeline) >= 5
    assert {q["id"] for q in stages[-1]["questions"]} == pipeline
    for stage in stages[:-1]:
        assert {q["stack"] for q in stage["questions"]} == {"java", "python", "aws"}
    for q in questions:
        original = lib.question(q["id"])
        assert all(original[k] == v for k, v in q.items())
        assert bank.section(original, "concepts"), q["id"]
    for stack, topic in [("java", "genai"), ("python", "python-genai"), ("aws", "aws-24")]:
        assert {q["id"] for q in lib.questions(stack, topic)} <= ids


def test_every_python_index_entry_has_a_foundation_and_a_quick_answer(lib):
    for card in lib.questions("python"):
        assert bank.section(card, "concepts").strip(), card["id"]
    cards = [q for q in lib.questions("python") if q["kind"] == "index"]
    assert len(cards) >= 345
    for card in cards:
        assert bank.section(card, "concepts"), card["title"]
        assert bank.section(card, "answer"), card["title"]
        if bank.CODE_LINK_RE.search(card["body"]):
            assert bank.section(card, "code"), card["title"]


def test_topics_match_the_job_requirement(lib):
    java = {t.id for t in lib.stack("java").topics}
    assert {"kafka", "rest-api", "microservices", "spring-boot", "java-core", "nosql", "splunk-observability",
            "performance", "genai"} <= java


def test_java_deep_dive_decks_have_answer_cards(lib):
    """A linked document can pass file coverage while supplying zero practice cards."""
    pdf = lib.questions("java", "product-backend-bank")
    assert [q["label"] for q in pdf] == (
        [f"Q{i}" for i in range(1, 198)] + [f"P{i}" for i in range(1, 7)]
    )
    categories = [q["section"].partition(" / ")[0] for q in pdf]
    from itertools import groupby
    assert [len(list(group)) for _, group in groupby(categories)] == [51, 34, 29, 30, 27, 26, 6]
    assert len({q["section"] for q in pdf[:197]}) == 24
    assert {q["level"] for q in pdf} == {"fresher", "mid", "senior", "architect"}
    assert all(q["level"] == "senior" for q in pdf[-6:])
    headless = lib.questions("java", "headless-architecture")
    patterns = [q for q in lib.questions("java", "architecture")
                if q["source"].endswith("/20_design_patterns_catalogue.md")]
    assert [q["label"] for q in headless] == [f"Q{i}" for i in range(1, 9)]
    assert [q["label"] for q in patterns] == [f"Q{i}" for i in range(1, 29)]
    assert all(q["body"].strip() for q in pdf + headless + patterns)


def test_vector_company_decks(lib):
    java = next(stack for stack in lib.summary() if stack["id"] == "java")
    company = {t["id"]: t["total"] for t in java["topics"] if t["company_interview"]}
    assert company["vector-java"] > 0
    assert company["vector-security-ai"] == 104
    cards = lib.questions("java", "vector-security-ai")
    assert [q["id"] for q in cards] == [f"vector-security-ai-{i:03}" for i in range(1, 105)]
    assert [q["level"] for q in cards[30:48]] == ["fresher"] * 4 + ["mid"] * 10 + ["senior"] * 3 + ["architect"]
    assert {q["level"] for q in cards[48:]} == {"mid", "senior", "architect"}
    assert all(bank.section(q, "answer") and bank.section(q, "concepts") for q in cards)


def test_scenario_answers_follow_the_format(lib):
    for q in lib.questions("java"):
        if q["kind"] != "scenario":
            continue
        keys = {s["key"] for s in q["sections"]}
        missing = {"scenario", "probe", "answer", "tradeoffs", "spoken"} - keys
        assert not missing, f"{q['source']} Q{q['num']} is missing sections {missing}"
        assert q["tags"], f"{q['source']} Q{q['num']} has no tags"


def test_question_ids_are_unique(lib):
    for s in lib.stacks:
        ids = [q["id"] for q in lib.questions(s.id)]
        assert len(ids) == len(set(ids))


def test_reported_pack_references_exist(lib):
    """The reported-interviews hub promises an answer per question: every "Bank N Qm" must be a real question."""
    pack = config.WORKSPACE_ROOT / "java" / "java-interview-prep"
    numbered = {}
    for q in lib.questions("java"):
        if q["kind"] == "scenario":
            bank = Path(q["source"]).name.split("_")[0]
            numbered.setdefault(bank, set()).add(q["num"])
    files = [pack / "reported-interviews" / "README.md"]
    for prefix in ("33", "66", "67", "68", "69", "88", "89", "95", "96", "97", "98", "99"):
        files += list((pack / "interview-scenarios").glob(prefix + "_*.md"))
    assert len(files) == 13
    for f in files:
        for bank, num in re.findall(r"[Bb]ank (\d+) Q(\d+)", f.read_text(encoding="utf-8")):
            assert int(num) in numbered.get(bank, ()), f"{f.name} refers to missing bank {bank} Q{num}"


def test_tracks_point_at_real_topics_and_stay_focused(lib):
    """A track must narrow the bank a lot, and the senior track must lean towards design more than the early one."""
    plans = {}
    for stack in ("java", "python"):
        ids = {t.id for t in lib.stack(stack).topics}
        for track in tracks.load(stack)["tracks"]:
            assert {f["topic"] for f in track["focus"]} <= ids, f"{stack}/{track['id']} names an unknown topic"
        for summary in tracks.summaries(stack):
            plan = tracks.plan(lib, stack, summary["id"])
            assert all(t["questions"] for t in plan["topics"]), f"{stack}/{summary['id']} has an empty topic"
            assert 60 <= plan["total"] <= 320, f"{stack}/{summary['id']} has {plan['total']} questions"
            chosen = [q["id"] for t in plan["topics"] for q in t["questions"]]
            assert len(chosen) == len(set(chosen))
            plans[stack, summary["id"]] = plan
    early, senior, architect = plans["java", "early"], plans["java", "senior"], plans["java", "architect"]
    assert senior["stages"]["senior"] > senior["stages"]["architect"]        # hands-on: depth leads
    assert architect["stages"]["architect"] > architect["stages"]["senior"]  # architect: design leads
    assert architect["stages"]["architect"] > senior["stages"]["architect"]
    assert "architect" not in early["stages"]
    assert early["stages"]["fresher"] > early["stages"].get("senior", 0)


def test_topic_tags_move_a_question_to_its_card(lib):
    coins = next(q for q in lib.questions("java") if q["title"].startswith("Find the least number of coins"))
    assert coins["topic"] == "coding"
    assert coins["id"] in {q["id"] for q in lib.topic("java", "coding").questions}
    assert coins["id"] not in {q["id"] for q in lib.topic("java", "spring-boot").questions}


def test_plans_for_other_people_hold_no_personal_material(lib):
    for summary in tracks.summaries("java"):
        for t in tracks.plan(lib, "java", summary["id"])["topics"]:
            for q in t["questions"]:
                full = lib.question(q["id"])
                assert not re.search(r"8[012]_company_chase|40_leadership|19-resume", full["source"]), full["title"]
                assert "hackathon" not in full["title"] and "Why Nagarro" not in full["title"]


def test_general_bucket_stays_small(lib):
    """If this grows, a topic's keywords need extending (skills/<stack>/NN_*.md)."""
    for s in lib.stacks:
        assert len(lib.questions(s.id, "general")) <= 10


def test_answer_map_reviewed_ids_exist(lib):
    """Retitling a question changes its id; the page build needs the reviewed list to follow."""
    reviewed = Path(__file__).resolve().parents[1] / "scripts" / "answer_map" / "reviewed"
    ids = [i for batch in reviewed.glob("batch*.json") for i in json.loads(batch.read_text())]
    assert ids
    known = {q["id"] for t in lib.stack("java").topics for q in lib.questions("java", t.id)}
    assert [i for i in ids if i not in known] == []


def test_spoken_answers_are_complete(lib):
    """A 60-second answer that stops mid-sentence is what a truncated draft looks like."""
    cut_off = []
    for stack in ("java", "python"):
        for q in lib.questions(stack):
            for sec in q.get("sections") or []:
                if sec["key"] == "spoken" and not re.search(r"[.!?][\"\u201d`*)]*\s*$", sec["md"]):
                    cut_off.append(q["title"])
    assert cut_off == []


def test_mock_round_works_for_the_all_deepdive_pdf_deck():
    """The PDF deck has only deep-dive cards, which the default round kinds exclude: it must still deliver."""
    from fastapi.testclient import TestClient
    from app.main import create_app
    with TestClient(create_app()) as c:
        qs = c.get("/api/round/java", params={"topics": "product-backend-bank", "n": 5}).json()
        assert len(qs) == 5 and {q["topic"] for q in qs} == {"product-backend-bank"}
        # an explicit kinds filter is still honoured, even when it leaves nothing
        assert c.get("/api/round/java", params={"topics": "product-backend-bank", "kinds": "scenario"}).json() == []


def test_pdf_deck_ids_are_pinned_so_retitling_keeps_progress(lib):
    """Every PDF card carries a ``qid:`` line, so its public id no longer depends on title or path."""
    from app.services import bank
    pdf = [q for q in lib.questions("java", "product-backend-bank") if q["kind"] == "deepdive"]
    assert len(pdf) == 203 and all(q.get("qid") == q["id"] for q in pdf)
    assert len({q["id"] for q in pdf}) == 203
    # ids recorded before pinning (hash of stack, source, label, title) are exactly what was pinned
    q1 = next(q for q in pdf if q["label"] == "Q1")
    assert q1["id"] == bank.stable_id("java", q1["source"], "Q1", q1["title"]) == "0c1f6b84e87a"


def test_source_map_agrees_with_the_live_deck():
    """The editorial CSV must not drift from the cards it describes."""
    import csv
    path = config.WORKSPACE_ROOT / "java" / "InterviewTopic" / "Product_Java_Backend_Source_Map.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    deck = {q["id"]: q for q in Library.load().questions("java", "product-backend-bank") if q["kind"] == "deepdive"}
    assert len(rows) == 487 and len({r["source_child"] for r in rows}) == 487
    levels = {"fresher", "mid", "senior", "architect"}
    statuses = {"needs-review", "pilot-reviewed", "pilot-modelled", "pilot-tested"}
    for r in rows:
        card = deck.get(r["coach_parent_id"])
        assert card is not None, f"{r['source_child']}: parent {r['coach_parent_id']} is not a live card"
        assert card["label"] == r["answer_label"] and card["level"] == r["coach_level"], r["source_child"]
        assert r["child_difficulty"] in levels and r["review_status"] in statuses, r["source_child"]
        if r["example_ref"]:
            assert (config.WORKSPACE_ROOT / r["example_ref"]).is_file(), f"{r['source_child']}: {r['example_ref']}"
        if r["review_status"] in ("pilot-tested", "pilot-modelled"):
            assert r["example_ref"], f"{r['source_child']} is marked {r['review_status']} without a linked program"
    assert {r["coach_parent_id"] for r in rows} == set(deck)       # every card has at least one mapped child


def test_mock_round_uses_authored_checkpoints_and_flags_reversed_wording(lib):
    from app.services.rehearsal import compare

    q = lib.question("9423eabb2581")
    def first(answer):
        points = compare(q, answer)["points"]
        assert len(points) == 3
        assert points[0]["reference"] == "Equal keys must have the same hash code."
        return points[0]

    assert first("Equal keys require identical hashCodes.")["status"] == "similar"
    points = compare(q, "Equal keys require identical hashCodes.")["points"]
    assert points[1]["status"] == "missing"
    reversed_claim = first("Equal keys do not need the same hash code.")
    assert reversed_claim["status"] == "check_meaning"
    assert "do not" in reversed_claim["excerpt"]
    collision = compare(q, "Unequal keys must always share a hash code.")["points"][1]
    assert collision["status"] == "check_meaning"
    assert "possible or required" in collision["reason"]
    assert first("I wrote a spreadsheet yesterday.")["status"] == "missing"
    q = lib.question("0c144d5b1f08")
    p = compare(q, "The backend derives allowed tenants from the signed-in identity.")["points"][0]
    assert p["status"] == "similar"

def test_aws_edition_coverage_and_pal_provenance(lib):
    topics = lib.stack("aws").topics
    assert len(topics) == 27
    ids, pal = set(), []
    for topic in topics:
        cards = topic.questions
        assert len(cards) == 10
        for card in cards:
            assert card["id"] not in ids
            ids.add(card["id"])
            for field in ("answer", "concepts", "why", "how", "source-and-review"):
                assert bank.section(card, field), (card["id"], field)
            assert "https://docs.aws.amazon.com/" in bank.section(card, "official-reference"), card["id"]
            pal.extend(s["key"] for s in card["sections"] if s["key"].startswith("pal-practice-"))
    assert sorted(pal) == [f"pal-practice-q{i:02}" for i in range(1, 16)]
    assert ids == {f"aws-{g:02}-{n:02}" for g in range(1, 28) for n in range(1, 11)}
    found = lib.find_questions("duplicate records", "aws", 0, 10)["questions"]
    assert "aws-01-05" in {q["id"] for q in found}
    assert all(q["stack"] == "aws" for q in found)
    assert "no longer be purchased" in bank.section(lib.question("aws-05-10"), "answer")
    for track in tracks.summaries("aws"):
        assert tracks.plan(lib, "aws", track["id"])["total"] > 0
