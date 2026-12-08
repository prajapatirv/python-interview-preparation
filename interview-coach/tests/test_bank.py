from app.services import bank

from conftest import CRIB, DEEP, GUIDE, SCENARIO


def test_scenario_questions_sections_and_tags():
    meta, intro, qs = bank.parse_questions(SCENARIO.lstrip())
    assert meta["skill"] == "kafka"
    assert intro == "Intro text."
    assert [q["num"] for q in qs] == [1, 2]
    q = qs[0]
    assert q["level"] == "senior"
    assert q["tags"] == ["rebalancing", "static-membership"]
    assert [s["key"] for s in q["sections"]] == ["scenario", "answer", "followups", "spoken"]
    assert "# not a heading" in bank.section(q, "answer")          # fenced '#' lines are not headings
    assert bank.followups(q) == ["Why not raise max.poll.interval.ms?"]


def test_crib_levels_map_onto_experience_bands():
    _, _, qs = bank.parse_questions(CRIB.lstrip())
    assert [q["level"] for q in qs] == ["fresher", "architect"]
    assert qs[0]["body"] == "A distributed log."


def test_deep_dive_question_ends_at_next_section_heading():
    _, _, qs = bank.parse_questions(DEEP.lstrip())
    assert [q["title"] for q in qs] == ["What is lag?", "Why rebalance?"]
    assert qs[1]["level"] is None
    assert "worked example" not in qs[1]["body"]


def test_guide_questions_keep_their_parent_section():
    _, _, qs = bank.parse_questions(GUIDE.lstrip())
    assert [(q["label"], q["section"]) for q in qs] == [
        ("Q1", "1. Core Java Fundamentals"), ("Q2", "8. Apache Kafka"), ("B1", "B. Fresher questions")]


def test_index_bullets():
    text = """### 01 — Python Core

**`01_data_structures.py`**

- **Q:** Why choose a tuple over a list,
  and when can it NOT be a key?
  roles: Backend, Lead
  objective: comparison
  **A:** Tuples are immutable.
  -> [link](x.py#L1)
- **Q:** Second question?
  **A:** Second answer.
"""
    qs = bank.parse_index(text)
    assert [q["title"] for q in qs] == ["Why choose a tuple over a list, and when can it NOT be a key?", "Second question?"]
    assert qs[0]["section"] == "01 — Python Core"
    assert qs[0]["roles"] == ["backend", "lead"]
    assert qs[0]["objective"] == "comparison"
    assert qs[0]["body"].startswith("Tuples are immutable.")


def test_index_foundation_preserves_summary_link_and_following_card():
    qs = bank.parse_index(
        "- **Q:** First?\n  **A:** Short answer.\n  [sample.py:2](sample.py#L2)\n"
        "  **Start here: the concepts**\n  Explanation.\n"
        "- **Q:** Second?\n  **A:** Plain answer."
    )
    assert bank.section(qs[0], "concepts") == "Explanation."
    assert bank.section(qs[0], "answer") == "Short answer.\n[sample.py:2](sample.py#L2)"
    assert "Explanation." in qs[0]["body"]
    assert qs[1]["sections"] == [] and qs[1]["body"] == "Plain answer."


def test_stable_id_is_deterministic():
    assert bank.stable_id("a", "b") == bank.stable_id("a", "b") != bank.stable_id("a", "c")


def test_guide_opening_keeps_unheaded_explanation_and_existing_sections():
    sections = bank.guide_sections("**Simple answer:** First line\ncontinues.\n\nExample.\n\n**Key points:**\n- One")
    assert [(s["key"], s["md"]) for s in sections] == [
        ("concepts", "First line\ncontinues."), ("answer", "Example."), ("key-points", "- One")]


def test_pinned_qid_is_read_in_either_order_and_kept_out_of_the_body():
    text = ("### Q1 [senior] First?\nqid: kafka-lag-spike\ntags: kafka, lag\n\n**The live scenario**\nx\n\n"
            "### Q2 [mid] Second?\ntags: a\n\nbody\n\n"
            "### Q3 [mid] Third?\nqid: Not Valid!\n\nbody\n")
    q1, q2, q3 = bank.parse_questions(text)[2]
    assert q1["qid"] == "kafka-lag-spike" and q1["tags"] == ["kafka", "lag"] and "qid" not in q1["body"]
    assert "qid" not in q2
    assert "qid" not in q3 and q3["body"].startswith("qid: Not Valid!")   # malformed: left as text, not an id


def test_code_excerpts_follow_index_links_and_stay_inside_the_content_root(tmp_path):
    (tmp_path / "01_core").mkdir()
    (tmp_path / "01_core" / "demo.py").write_text("x = 1\n\ndef f():\n    return 2\n\ny = 3\n", encoding="utf-8")
    body = ("Short answer.\n→ [demo.py:3](01_core/demo.py#L3)\n→ [demo.py:3](01_core/demo.py#L3)\n"
            "→ [secret.py:1](../secret.py#L1)")
    md = bank.code_excerpts(body, tmp_path)
    assert md.count("```python") == 1                     # duplicate link shown once, escaping link ignored
    assert "def f():\n    return 2\n```" in md and "y = 3" not in md   # stops at the next blank line
    assert bank.code_excerpts("no links here", tmp_path) == ""
