from contextlib import closing

import pytest

from app import config
from app.knowledge.api import published_questions
from app.knowledge.engine import Registry, connect, decide, gaps, sync
from app.knowledge.evidence import RepositoryEvidence
from app.knowledge.planning import plan
from app.knowledge.pilot import shortlist


def card(qid):
    return dict(id=qid, title="Explain FastAPI", stack="python", topic="web", roles=["backend"],
                level="mid", objective="concept", body="Answer", tags=[], sections=[])


def test_pilot_rotates_stacks_even_when_topic_counts_differ(tmp_path):
    records = [{**card(str(i)), "title": str(i), "stack": "java" if i < 5 else "python",
                "topic": str(i) if i < 5 else "core"} for i in range(8)]
    with closing(connect(tmp_path / "pilot.db")) as db:
        sync(db, records, Registry())
        assert [q["stack"] for q in shortlist(db, 4)["items"]] == ["java", "python", "java", "python"]


def test_pilot_counts_accepted_clusters_and_excludes_decided_revisions(tmp_path):
    records = [card("a"), card("b"), {**card("c"), "title": "Cancellation"},
               {**card("d"), "title": "Decorators"}]
    with closing(connect(tmp_path / "pilot.db")) as db:
        sync(db, records, Registry())
        before = shortlist(db, 4)
        assert before["selected"] == 3 and before["shortfall"] == 1
        assert before == shortlist(db, 4)
        for qid, accepted in (("a", True), ("c", False)):
            digest = db.execute("SELECT digest FROM candidates WHERE qid=?", (qid,)).fetchone()[0]
            decide(db, digest, "reviewer", "fixture", accepted)
        after = shortlist(db, 3)
        assert [item["qid"] for item in after["items"]] == ["d"]
        assert after["published"] == 1 and after["shortfall"] == 1
        assert shortlist(db, 1)["selected"] == 0


def test_checkpoint_review_and_revision_visibility(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    records = [card("a"), card("b")]
    registry = Registry()
    with closing(connect(tmp_path / "knowledge.db")) as db:
        job = sync(db, records, registry, page_size=1, max_pages=1)
        assert not job["complete"] and job["processed"] == 1
        assert not db.execute("SELECT * FROM candidates").fetchall()
        assert sync(db, records, registry)["complete"]
        sync(db, reversed(records), registry)
        assert db.execute("SELECT count(*) FROM revision").fetchone()[0] == 2
        for row in db.execute("SELECT digest FROM candidates").fetchall():
            decide(db, row[0], "test reviewer", "fixture verified", True)
        assert published_questions(concept="FastAPI", role="backend", limit=1) == {"items": [records[0]], "next": None}
        assert published_questions(after="a", limit=1)["items"] == []
        assert published_questions(role="architect", limit=1)["items"] == []
        assert max(item["published"] for item in gaps(db, registry)) == 1
        targets = [dict(priority=0, concept="FastAPI", role="backend"),
                   dict(priority=0, concept="FastAPI", version="FastAPI 0.90")]
        result = plan(db, targets)
        assert [cell["action"] for cell in result] == ["commission", "covered"]
        assert result[1]["published"] == 1
        digest = db.execute("SELECT digest FROM candidates WHERE qid='a'").fetchone()[0]
        records[0]["body"] = "Correction"
        sync(db, records[:1], registry)
        assert published_questions(limit=10)["items"] == []
        with pytest.raises(ValueError):
            decide(db, digest, "test reviewer", "stale", True)


def test_public_api_pages_approved_snapshots(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import create_app

    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    url = "/api/knowledge/questions"
    with TestClient(create_app()) as client:
        assert client.get(url).json() == {"items": [], "next": None}
        records = [card("a"), {**card("b"), "title": "FastAPI cancellation"}]
        with closing(connect(tmp_path / "knowledge.db")) as db:
            sync(db, records, Registry())
            for row in db.execute("SELECT digest FROM candidates").fetchall():
                decide(db, row[0], "fixture", "verified fixture answer", True)
        first = client.get(url, params={"limit": 1, "q": "fastapi", "level": "mid"}).json()
        assert first == {"items": [records[0]], "next": "a"}
        assert client.get(url, params={"after": first["next"]}).json() == {"items": [records[1]], "next": None}
        assert client.get(url, params={"limit": 101}).status_code == 422


def test_pilot_evidence_tracks_links_and_child_scope(tmp_path):
    folder = tmp_path / "java/InterviewTopic"
    folder.mkdir(parents=True)
    (folder / "Product_Java_Backend_Source_Map.csv").write_text(
        "coach_parent_id,source_child,review_status,example_ref,answer_file,answer_label\n"
        "a,child1,pilot-tested,example.py,qa.md,Q1\n"
        "a,child2,needs-review,,qa.md,Q2\n", encoding="utf8")
    (tmp_path / "qa.md").touch()
    (tmp_path / "example.py").touch()
    q = dict(card("a"), source="qa.md", label="Q1", body=
             "[doc](https://example.org) [fixture](example.py) [missing](missing.md)\n"
             "```python\n[ignored](oops)\n```")
    evidence = RepositoryEvidence(tmp_path).inspect(q)
    assert evidence["missing"] == []
    assert [r["status"] for r in evidence["references"]] == [
        "external-unchecked", "local-file-present", "local-file-missing"]
    assert [c["child"] for c in evidence["mapped_children"]] == ["child1"]
    assert evidence["mapped_children"][0]["example_present"]


def test_reviewer_workflow_uses_server_identity_and_rejects_stale_writes(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import create_app
    from app.services.auth import User, current_user

    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    with closing(connect(tmp_path / "knowledge.db")) as db:
        records = [card("a"), {**card("b"), "title": "Second question"}]
        sync(db, records, Registry())
    app = create_app()
    app.dependency_overrides[current_user] = lambda: User("learner")
    base = "/api/knowledge/pilot"
    body = {"decision": "approve", "evidence": "Compared with fixture output"}
    with TestClient(app) as client:
        assert client.get(base).status_code == 403
        assert client.post(base + "/invalid", json=body).status_code == 403
        app.dependency_overrides[current_user] = lambda: User("editor", "reviewer")
        first, second = client.get(base).json()["items"]
        url = base + "/" + first["digest"]
        assert client.get(url).json()["question"]["id"] == first["qid"]
        assert client.post(url, json={**body, "evidence": " "}).status_code == 422
        assert client.post(url, json=body).status_code == 200
        assert client.post(url, json=body).status_code == 409
        with closing(connect(tmp_path / "knowledge.db")) as db:
            assert db.execute("SELECT reviewer FROM review").fetchone()[0] == "editor"
            sync(db, [], Registry())
        assert client.post(base + "/" + second["digest"], json=body).status_code == 409
