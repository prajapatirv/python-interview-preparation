from app.services import ai


def test_explain_reads_the_selected_level_and_preserves_followup_answers():
    card = {"title": "Why use a cache?", "body": "Stored summary.", "sections": [
        {"key": "tradeoffs", "label": "Trade-offs", "md": "Expiration bounds stale reads."},
        {"key": "followups", "label": "Follow-ups", "md": "What limits memory? An eviction policy."},
    ]}
    ctx = {"question": card}
    assert "Stored summary." in ai.mock_answer({"mode": "explain"}, ctx)
    third = ai.mock_answer({"mode": "explain", "depth": 3}, ctx)
    assert "Expiration bounds stale reads." in third
    assert "An eviction policy." not in third
    assert "An eviction policy." in ai.mock_answer({"mode": "explain", "depth": 4}, ctx)
    assert "No curated explanation" in ai.mock_answer({"mode": "explain", "depth": 6}, ctx)


def test_basics_keeps_the_cards_own_foundation_or_linked_example():
    unrelated = {"title": "Another topic", "sections": [
        {"key": "concepts", "md": "Unrelated explanation."}]}
    card = {"title": "Iteration", "body": "Iterators return values on demand.",
            "sections": [{"key": "code", "md": "next(it)"}]}
    ctx = {"question": card, "refs": [unrelated]}
    result = ai.mock_answer({"mode": "basics"}, ctx)
    assert "next(it)" in result and "Unrelated explanation." not in result
    card["sections"].append({"key": "concepts", "md": "Pull one item at a time."})
    assert "Pull one item at a time." in ai.mock_answer({"mode": "basics"}, ctx)
