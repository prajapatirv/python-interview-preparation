"""API behaviour in offline mock mode (no network, no key)."""
import json


def test_status_and_stacks(client):
    st = client.get("/api/status").json()
    assert st["ai"]["provider"] == "mock"
    stacks = client.get("/api/stacks").json()
    assert stacks[0]["id"] == "java"
    assert {t["id"] for t in stacks[0]["topics"]} == {"kafka", "java-core", "general"}


def test_topic_detail(client):
    t = client.get("/api/topics/java/kafka").json()
    assert t["examples"]["files"] == ["01_demo.java"]
    assert {d["path"] for d in t["docs"]} == {"java/prep/deep_dive/12_kafka.md", "java/prep/topics/09-kafka.md"}
    assert client.get("/api/topics/java/nope").status_code == 404


def test_search_ranks_the_scenario_first(client):
    hits = client.get("/api/search/java", params={"q": "How can we do rebalancing in Kafka?"}).json()
    assert hits[0]["title"] == "How do you handle consumer-group rebalancing in production?"


def test_ask_streams_grounded_answer(client):
    r = client.post("/api/ai", json={"mode": "ask", "stack": "java", "text": "kafka rebalancing in production"})
    assert r.status_code == 200
    refs = json.loads(r.headers["x-ai-refs"])
    assert refs[0]["kind"] == "scenario"
    assert "Closest answer in your bank" in r.text


def test_interview_mode_returns_a_scores_line(client):
    qid = next(q["id"] for q in client.get("/api/topics/java/kafka").json()["questions"] if q["num"] == 1
               and q["kind"] == "scenario")
    r = client.post("/api/ai", json={"mode": "interview", "stack": "java", "question_id": qid,
                                     "answer": "In production we had 400k lag during deploys, so we used static "
                                               "membership and monitored rebalancing; the trade-off is slower failover."})
    assert "### Scorecard" in r.text
    assert r.text.strip().splitlines()[-1].startswith("SCORES: scenario=")
    assert "Why not raise max.poll.interval.ms?" in r.text           # follow-up comes from the bank


def test_bad_requests(client):
    assert client.post("/api/ai", json={"mode": "nope", "stack": "java"}).status_code == 400
    assert client.post("/api/ai", json={"mode": "explain", "stack": "java"}).status_code == 400
    assert client.post("/api/ai", json={"mode": "ask", "stack": "cobol"}).status_code == 400
    assert client.get("/api/doc", params={"path": "../../etc/passwd"}).status_code == 404


def test_round_prefers_scenarios(client):
    qs = client.get("/api/round/java", params={"topics": "kafka", "n": 2}).json()
    assert [q["kind"] for q in qs] == ["scenario", "scenario"]


def test_save_validates_format(client):
    bad = client.post("/api/questions/save", json={"stack": "java", "topic": "kafka", "markdown": "just text"})
    assert bad.status_code == 422
    md = "### Q0 [mid] What is a partition?\ntags: partitions\n\n**The live scenario**\nX.\n\n**60-second answer**\nY.\n"
    ok = client.post("/api/questions/save", json={"stack": "java", "topic": "kafka", "markdown": md})
    assert ok.status_code == 200
    titles = [q["title"] for q in client.get("/api/topics/java/kafka").json()["questions"]]
    assert "What is a partition?" in titles                          # visible right after the reload


def test_jd_mode_ranks_topics(client):
    r = client.post("/api/ai", json={"mode": "jd", "stack": "java",
                                     "text": "Strong Kafka: partitions, consumer groups, rebalancing. Java equals/hashCode."})
    tops = json.loads(r.headers["x-ai-topics"])
    assert tops[0]["id"] == "kafka"

def test_global_question_search_and_pagination(client):
    exact = client.get("/api/questions/search", params={"q": "What is a consumer group?"}).json()
    card = exact["questions"][0]
    assert card["title"] == "What is a consumer group?"
    assert client.get("/api/question/" + card["id"]).json()["stack"] == card["stack"]
    by_id = client.get("/api/questions/search", params={"q": card["id"]}).json()
    assert by_id["questions"][0]["id"] == card["id"]
    params = {"q": "Kafka", "scope": "java", "limit": 1}
    first = client.get("/api/questions/search", params=params).json()
    second = client.get("/api/questions/search", params={**params, "offset": 1}).json()
    assert first["total"] == second["total"] > 1
    assert first["questions"][0]["id"] != second["questions"][0]["id"]
    assert client.get("/api/questions/search", params={"q": "xyznohit"}).json()["total"] == 0
    assert client.get("/api/questions/search", params={"q": "Kafka", "offset": -1}).status_code == 422


def test_local_round_compares_only_selected_card_and_never_calls_ai(client, monkeypatch):
    from app.services import ai

    def unexpected_provider():
        raise AssertionError("local practice accessed an AI provider")

    q = next(q for q in client.get("/api/topics/java/kafka").json()["questions"]
             if q["kind"] == "scenario" and q["num"] == 1)
    monkeypatch.setattr(ai, "mode", unexpected_provider)
    def compare(answer):
        return client.post("/api/round/compare", json={"question_id": q["id"], "answer": answer})

    result = compare("Use the cooperative-sticky assignor.").json()
    assert result["question_id"] == q["id"]
    assert any(p["excerpt"] for p in result["points"])
    assert "max.poll.interval.ms" in result["follow_up"]
    unrelated = compare("A sandwich tastes delicious.").json()
    assert unrelated["points"] and all(not p["excerpt"] for p in unrelated["points"])
    assert compare("   ").status_code == 422
    assert client.post("/api/round/compare", json={"question_id": "unknown", "answer": "hello"}).status_code == 404


def test_local_round_understands_glossary_expansion_and_handles_code_only_cards():
    from app.services import rehearsal

    card = {"id": "jvm", "body": "The JVM manages application memory.", "sections": []}
    result = rehearsal.compare(card, "The Java virtual machine manages application memory.")
    assert "jvm" in result["points"][0]["terms"]
    assert rehearsal.compare({**card, "body": "```java\nreturn 42;\n```"}, "42")["points"] == []


def test_one_shared_plural_word_does_not_establish_a_passage_match():
    from app.services import rehearsal

    card = {"id": "offset", "body": "Consumers commit offsets.", "sections": []}
    result = rehearsal.compare(card, "Consumers.")
    assert not result["points"][0]["excerpt"]


def test_live_request_budget_stops_dispatch(client, monkeypatch):
    from app import config
    from app.services import ai

    calls = []

    async def stream(req, ctx):
        calls.append(req["text"])
        yield "response"

    monkeypatch.setattr(config, "AI_DAILY_REQUEST_LIMIT", 1)
    monkeypatch.setattr(ai, "mode", lambda: "claude")
    monkeypatch.setattr(ai, "stream_answer", stream)
    body = {"mode": "ask", "stack": "java", "text": "Kafka"}
    assert client.post("/api/ai", json=body).status_code == 200
    assert client.post("/api/ai", json=body).status_code == 429
    assert calls == ["Kafka"]
    store = client.app.state.store
    assert not store.reserve_ai_requests("another", 2, 1)
    assert store.reserve_ai_requests("another", 1, 1)


def test_whole_bank_tool_lookup_and_budget(client, monkeypatch):
    from app import config
    from app.services import ai

    calls = []

    async def plan(question):
        calls.append(question)
        return "rebalancing"

    async def answer(req, ctx):
        assert any("rebalancing" in q["title"] for q in ctx["refs"])
        yield "grounded answer"

    monkeypatch.setattr(config, "AI_DAILY_REQUEST_LIMIT", 2)
    monkeypatch.setattr(ai, "mode", lambda: "claude")
    monkeypatch.setattr(ai, "plan_bank_search", plan)
    monkeypatch.setattr(ai, "stream_answer", answer)
    body = {"mode": "ask", "stack": "java", "scope": "all", "text": "group instability"}
    response = client.post("/api/ai", json=body)
    assert response.text == "grounded answer"
    assert response.headers["X-AI-Search-Terms"] == '"rebalancing"'
    assert "rebalancing" in response.headers["X-AI-Refs"]
    assert client.post("/api/ai", json=body).status_code == 429
    assert calls == ["group instability"]


def test_planned_search_with_no_hits_retries_literal_query(client, monkeypatch):
    from app.services import ai

    async def plan(question):
        return "zzzxxyy"

    monkeypatch.setattr(ai, "mode", lambda: "claude")
    monkeypatch.setattr(ai, "plan_bank_search", plan)
    monkeypatch.setattr(ai, "stream_answer", ai._stream_mock)
    response = client.post("/api/ai", json={"mode": "ask", "stack": "java", "scope": "all", "text": "Kafka"})
    assert "Closest answer" in response.text
    assert "X-AI-Search-Terms" not in response.headers


def test_offline_whole_bank_uses_original_cards(client):
    body = {"mode": "ask", "stack": "java", "scope": "all", "text": "rebalancing"}
    response = client.post("/api/ai", json=body)
    assert response.status_code == 200 and "Closest answer" in response.text
    assert "rebalancing" in response.headers["X-AI-Refs"]
    assert "No matching bank cards" in client.post("/api/ai", json={**body, "text": "qqxxyyzz"}).text
