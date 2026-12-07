import json
import sqlite3
from contextlib import closing
from datetime import date
from io import BytesIO
from urllib.error import HTTPError

import pytest

from app.knowledge import stackoverflow as so


def test_discovery_validates_permission_before_fetch(tmp_path):
    manifest = tmp_path / "grant.json"
    grant = {"scope": so.SCOPE, "tags": ["python"], "expires": "9999-12-31",
             "project_reviewer": "fixture", "license_review": "fixture", "attribution": "fixture",
             "written_consent_file": "consent.txt"}
    with closing(sqlite3.connect(":memory:")) as db:
        for overrides in ({"expires": "2000-01-01"}, {"tags": "python"}, {}):
            manifest.write_text(json.dumps(grant | overrides))
            with pytest.raises(ValueError):
                so.collect(db, "python", date(2020, 1, 1), manifest, fetch=lambda *_: pytest.fail("unexpected fetch"))


def test_discovery_retries_same_page_and_persists_metadata(tmp_path):
    manifest = tmp_path / "grant.json"
    (tmp_path / "consent.txt").write_text("offline test fixture")
    manifest.write_text(json.dumps({"scope": so.SCOPE, "tags": ["python"], "expires": "9999-12-31",
                                   "project_reviewer": "fixture", "license_review": "fixture",
                                   "attribution": "fixture", "written_consent_file": "consent.txt"}))
    day = date(2020, 1, 1)
    item = dict(question_id=42, title="A &amp; B", tags=["python"], answer_count=0,
                creation_date=so.query("python", day, 1)["fromdate"])
    calls = []
    results = iter([{"items": [{"name": "python"}]},
                    HTTPError("unused", 429, "limited", {"Retry-After": "90"}, BytesIO(b'{"backoff":120}')),
                    {"items": [item], "has_more": False}])

    def fetch(endpoint, params):
        calls.append((endpoint, params.get("page")))
        result = next(results)
        if isinstance(result, HTTPError):
            raise result
        return result

    with closing(sqlite3.connect(tmp_path / "local.db")) as db:
        def run(now):
            return so.collect(db, "python", day, manifest, fetch=fetch, clock=lambda: now)

        assert run(0)["status"] == "tag-verified"
        assert run(60)["retry_in"] == 120
        assert run(179)["status"] == "paused"
        assert run(180)["stored"] == 1
        assert run(240)["stored"] == 0
        assert calls == [("tags/python/info", None), ("questions", 1), ("questions", 1)]
        assert json.loads(db.execute("SELECT metadata FROM so_lead").fetchone()[0])["title"] == "A & B"
