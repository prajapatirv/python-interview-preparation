"""Versioned rubrics and the objective / roles card metadata."""
import asyncio

import pytest

from app import config
from app.services import bank, checker, rubrics, submissions
from app.services.library import Library

CODING = ("Use a hash map from value to index. Scan once, look up target minus the current value before storing it, "
          "because that stops an element pairing with itself. Time is O(n) and space is O(n). Edge cases: an empty "
          "array, duplicates such as [3,3], and overflow, so use long for the sum.")
STORY = ("Our checkout p95 rose from 300 ms to 4 s while CPU stayed flat. I pulled a thread dump and a trace showing "
         "requests waiting for database connections. I moved the payment call out of the transaction. The result was "
         "p95 back to 280 ms and I added an alert on pool wait. Next time I would load test the dependency first.")


def test_default_rubric_is_the_original_five_dimensions():
    assert rubrics.keys(None) == ["scenario", "depth", "tradeoffs", "monitoring", "clarity"]
    assert rubrics.keys("no-such-rubric") == rubrics.keys(rubrics.DEFAULT)
    assert checker.DIM_KEYS == rubrics.keys(rubrics.DEFAULT)


def test_default_prompt_is_unchanged_so_old_prompt_versions_stay_comparable():
    assert checker.CHECK_FORMAT == checker.check_format("coach-v1")
    assert '"scores": {"scenario": 1-5, "depth": 1-5, "tradeoffs": 1-5, "monitoring": 1-5, "clarity": 1-5}' in checker.CHECK_FORMAT
    versions = {checker.prompt_version(r) for r in rubrics.RUBRICS}
    assert len(versions) == len(rubrics.RUBRICS)                 # each rubric has its own prompt version
    assert checker.prompt_version("coding-v1") != checker.PROMPT_VERSION


def test_rubric_follows_the_question_objective():
    assert rubrics.id_for({"objective": "coding"}) == "coding-v1"
    assert rubrics.id_for({"objective": "behavioral"}) == "behavioral-v1"
    assert rubrics.id_for({"objective": "comparison"}) == "coach-v1"
    assert rubrics.id_for({}) == "coach-v1" and rubrics.id_for(None) == "coach-v1"


def test_attempts_stored_before_versioning_read_as_the_default_rubric():
    old = {"scores": {"scenario": 3, "depth": 4, "tradeoffs": 2, "monitoring": 3, "clarity": 4}}
    assert rubrics.attempt_rubric(old) == "coach-v1"
    assert rubrics.attempt_rubric({"rubric": "unknown-future"}) == "coach-v1"
    assert rubrics.gate_scores(old) == {"depth": 4, "tradeoffs": 2}


@pytest.mark.parametrize("rid, text", [("coding-v1", CODING), ("behavioral-v1", STORY)])
def test_mock_scores_use_the_rubrics_own_dimensions(rid, text):
    out = checker.normalise(checker.mock_check(None, text, [], rid), set(), rid)
    assert set(out["scores"]) == set(rubrics.keys(rid))
    assert all(1 <= v <= 5 for v in out["scores"].values())
    assert sum(out["scores"].values()) / 5 > 2.5                 # a good answer is not scored as a bad one


def test_normalise_ignores_scores_for_a_different_rubric():
    raw = {"scores": {"scenario": 5, "correctness": 4}}
    assert checker.normalise(raw, set(), "coding-v1")["scores"]["correctness"] == 4
    assert "scenario" not in checker.normalise(raw, set(), "coding-v1")["scores"]
    assert checker.normalise(raw, set(), "coach-v1")["scores"]["scenario"] == 5


def test_gate_uses_each_rubrics_mapped_dimensions():
    def attempt(check):
        return {"check": check, "answer_text": "word " * 200, "provider": "claude"}
    good = {"claims": [], "rubric": "coding-v1",
            "scores": {"correctness": 5, "mechanism": 5, "complexity": 5, "edge_cases": 3, "clarity": 4}}
    assert submissions.gate(attempt(good))["passed"]
    weak = dict(good, scores=dict(good["scores"], complexity=2))
    assert any("trade-offs" in r for r in submissions.gate(attempt(weak))["reasons"])
    assert submissions.gate(attempt({"claims": [], "scores": {"depth": 5, "tradeoffs": 5}}))["passed"]   # old shape


def test_parser_reads_objective_and_roles_in_any_order():
    md = ("### Q1 [mid] A comparison question about locks and volatile fields.\n"
          "roles: Backend, Lead\nobjective: comparison\nqid: abc12345\ntags: x\n\n**60-second answer**\nFine.\n")
    q = bank.parse_questions(md)[2][0]
    assert (q["objective"], q["roles"], q["qid"], q["tags"]) == ("comparison", ["backend", "lead"], "abc12345", ["x"])
    bad = bank.parse_questions(md.replace("objective: comparison", "objective: nonsense"))[2][0]
    assert "objective" not in bad                                # unknown values are not silently accepted


# ---- the real repo -------------------------------------------------------------------------------------

real = pytest.mark.skipif(not (config.WORKSPACE_ROOT / "java" / "java-interview-prep").is_dir(),
                          reason="real content repos not present")


@real
def test_pdf_deck_objectives_pick_the_expected_rubric():
    lib = Library.load()
    deck = [q for q in lib.questions("java", "product-backend-bank") if q["kind"] == "deepdive"]
    by_label = {q["label"]: q for q in deck}
    assert by_label["Q1"]["objective"] == "coding" and by_label["Q20"]["objective"] == "coding"
    assert by_label["Q106"]["objective"] == "comparison"        # "synchronized vs volatile"
    assert all(by_label[f"P{i}"]["objective"] == "behavioral" for i in range(1, 7))
    assert all(q["objective"] == "coding" for q in deck if q["section"].startswith("DSA"))
    assert all(q["objective"] in ("", *bank.OBJECTIVES) for q in deck)

    async def run(label, answer):
        q = by_label[label]
        return await checker.check_answer(lib, {"stack": "java", "question_id": q["id"], "answer": answer})
    coding = asyncio.run(run("Q1", CODING))
    story = asyncio.run(run("P2", STORY))
    assert coding["rubric"] == "coding-v1" and set(coding["scores"]) == set(rubrics.keys("coding-v1"))
    assert story["rubric"] == "behavioral-v1" and set(story["scores"]) == set(rubrics.keys("behavioral-v1"))
    assert [d[0] for d in coding["rubric_dims"]] == rubrics.keys("coding-v1")
    plain = asyncio.run(run("Q106", "synchronized gives mutual exclusion and visibility; volatile gives visibility only."))
    assert plain["rubric"] == "coach-v1"
