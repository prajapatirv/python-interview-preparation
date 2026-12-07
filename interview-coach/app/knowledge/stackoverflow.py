"""Bounded Stack Overflow discovery for editorial review. No learner publication path."""
import html
import json
import sqlite3
import time
from contextlib import closing
from datetime import date, datetime, time as daytime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

TAGS = {"java", "python", "spring-boot", "apache-kafka", "python-asyncio", "fastapi",
        "postgresql", "langchain", "spring-ai", "django", "sqlalchemy"}
SCOPE = "stackoverflow-question-metadata-for-local-interview-review"
SCHEMA = """
CREATE TABLE IF NOT EXISTS so_cursor(
    tag TEXT, day TEXT, page INTEGER NOT NULL, done INTEGER NOT NULL,
    PRIMARY KEY(tag, day));
CREATE TABLE IF NOT EXISTS so_throttle(slot INTEGER PRIMARY KEY, until_time INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS so_lead(
    question_id INTEGER PRIMARY KEY, metadata TEXT NOT NULL, authorization TEXT NOT NULL);
"""


def query(tag, day, page):
    if tag not in TAGS:
        raise ValueError("Select a configured technology tag")
    start = int(datetime.combine(day, daytime.min, timezone.utc).timestamp())
    return dict(site="stackoverflow", tagged=tag, fromdate=start, todate=start + 86399,
                sort="creation", order="asc", page=page, pagesize=25)


def authorization(path, tag):
    if not path:
        raise ValueError("Live discovery requires a reviewed source manifest")
    grant = json.loads(path.read_text(encoding="utf8"))
    if (not isinstance(grant, dict) or grant.get("scope") != SCOPE
            or not isinstance(grant.get("tags"), list) or tag not in grant["tags"]
            or not isinstance(grant.get("expires"), str)
            or date.fromisoformat(grant["expires"]) < datetime.now(timezone.utc).date()):
        raise ValueError("Authorization does not cover this operation, tag or date")
    for key in ("project_reviewer", "license_review", "attribution", "written_consent_file"):
        if not isinstance(grant.get(key), str) or not grant[key].strip():
            raise ValueError(f"Missing manifest field {key}")
    consent = path.parent / grant["written_consent_file"]
    if not consent.is_file() or not consent.stat().st_size:
        raise ValueError("Written source permission evidence is missing")
    return grant


def request_page(endpoint, params):
    url = "https://api.stackexchange.com/2.3/" + endpoint + "?" + urlencode(params)
    with urlopen(url, timeout=15) as response:
        return json.load(response)


def retry_delay(error, now):
    header = error.headers.get("Retry-After", "") if error.headers else ""
    delay = 60
    if header.isdigit():
        delay = max(delay, int(header))
    elif header:
        try:
            delay = max(delay, int(parsedate_to_datetime(header).timestamp()) - now)
        except (ValueError, TypeError, OverflowError):
            pass
    try:
        wrapper = json.loads(error.read(8192))
        if isinstance(wrapper, dict):
            delay = max(delay, int(wrapper.get("backoff", 0)))
    except (ValueError, TypeError, OSError, AttributeError):
        pass
    return delay


def collect(conn, tag, day, manifest, fetch=request_page, clock=time.time):
    """One request per invocation. Store cursor and results together in a separate local DB."""
    query(tag, day, 1)
    if day >= datetime.now(timezone.utc).date():
        raise ValueError("Choose a completed UTC day")
    grant = authorization(manifest, tag)
    conn.executescript(SCHEMA)
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        now = int(clock())
        cooldown = conn.execute("SELECT until_time FROM so_throttle WHERE slot=1").fetchone()
        if cooldown and cooldown[0] > now:
            return dict(status="paused", retry_in=cooldown[0] - now)
        cursor = conn.execute("SELECT page,done FROM so_cursor WHERE tag=? AND day=?",
                              (tag, day.isoformat())).fetchone()
        if cursor and cursor[1]:
            return dict(status="complete", stored=0)
        page = cursor[0] if cursor else 0
        endpoint = "questions" if page else f"tags/{tag}/info"
        params = query(tag, day, page) if page else {"site": "stackoverflow"}
        try:
            result = fetch(endpoint, params)
        except HTTPError as exc:
            with closing(exc):
                delay = retry_delay(exc, int(clock()))
            conn.execute("INSERT OR REPLACE INTO so_throttle VALUES (1,?)", (int(clock()) + delay,))
            return dict(status="request-failed", http_status=exc.code, retry_in=delay)
        except (OSError, ValueError):
            conn.execute("INSERT OR REPLACE INTO so_throttle VALUES (1,?)", (int(clock()) + 60,))
            return dict(status="request-failed", retry_in=60)
        delay = max(60, int(result.get("backoff", 0)))
        if result.get("quota_remaining") == 0:
            delay = max(delay, 86400)
        conn.execute("INSERT OR REPLACE INTO so_throttle VALUES (1,?)", (int(clock()) + delay,))
        items = result["items"]
        if not page and not any(item.get("name") == tag for item in items):
            return dict(status="unknown-tag", tag=tag)
        leads = []
        for item in (items if page else ()):
            if tag not in item["tags"] or not params["fromdate"] <= item["creation_date"] <= params["todate"]:
                continue
            qid = int(item["question_id"])
            answer = item.get("accepted_answer_id")
            metadata = dict(question_id=qid, title=html.unescape(item["title"]), tags=item["tags"],
                            source="Stack Overflow", link=f"https://stackoverflow.com/questions/{qid}",
                            owner=item.get("owner", {}).get("display_name"), owner_link=item.get("owner", {}).get("link"),
                            content_license=item.get("content_license"), creation_date=item["creation_date"],
                            answer_count=item["answer_count"],
                            accepted_answer=f"https://stackoverflow.com/a/{int(answer)}" if answer else None)
            leads.append((qid, json.dumps(metadata), json.dumps(grant)))
        conn.executemany("INSERT OR REPLACE INTO so_lead VALUES (?,?,?)", leads)
        done = bool(page and not result["has_more"])
        conn.execute("INSERT OR REPLACE INTO so_cursor VALUES (?,?,?,?)",
                     (tag, day.isoformat(), page + 1, int(done)))
        status = "complete" if done else "page-stored"
        return dict(status=status if page else "tag-verified",
                    stored=len(leads), next_page=None if done else page + 1, retry_in=delay)


def configure(commands):
    parser = commands.add_parser("stackoverflow", help="Preview or collect local editorial leads")
    parser.add_argument("action_so", choices=("preview", "collect", "leads"))
    parser.add_argument("--tag", choices=sorted(TAGS), default="python")
    parser.add_argument("--day", type=date.fromisoformat)
    parser.add_argument("--manifest", type=Path)


def run(args, parser):
    if args.action_so != "leads" and args.day is None:
        parser.error("--day YYYY-MM-DD is required")
    if args.action_so == "preview":
        return dict(mode="offline-preview", endpoint="questions", parameters=query(args.tag, args.day, 1))
    path = args.db.with_name(args.db.name + ".stackoverflow")
    if args.action_so == "leads" and not path.exists():
        return []
    with closing(sqlite3.connect(path)) as conn:
        if args.action_so == "leads":
            conn.executescript(SCHEMA)
            return [json.loads(row[0]) for row in conn.execute("""
                SELECT metadata FROM so_lead WHERE EXISTS
                (SELECT 1 FROM json_each(metadata,'$.tags') WHERE value=?)
                ORDER BY question_id DESC LIMIT 100""", (args.tag,))]
        try:
            return collect(conn, args.tag, args.day, args.manifest)
        except (ValueError, KeyError, OSError) as exc:
            parser.error(str(exc))
