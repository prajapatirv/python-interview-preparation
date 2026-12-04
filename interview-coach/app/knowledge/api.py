"""Learner publication queries and reviewer-only pilot decisions."""
import json
import sqlite3
from contextlib import closing

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from .. import config
from ..api.routes import reviewer
from ..services.auth import User
from .engine import decide
from .evidence import RepositoryEvidence
from .pilot import shortlist

router = APIRouter(prefix="/api/knowledge")


def review_connection():
    path = config.DATA_DIR / "knowledge.db"
    if not path.exists():
        raise HTTPException(404, "Run the knowledge sync to initialize the pilot")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


@router.get("/pilot", dependencies=[Depends(reviewer)])
def pilot_queue(limit: int = Query(20, ge=1, le=100)):
    with closing(review_connection()) as conn:
        packet = shortlist(conn)
    return {**packet, "items": packet["items"][:limit]}


@router.get("/pilot/{digest}", dependencies=[Depends(reviewer)])
def pilot_question(digest: str):
    with closing(review_connection()) as conn:
        row = conn.execute("SELECT payload FROM candidates WHERE digest=?", (digest,)).fetchone()
    if not row:
        raise HTTPException(404, "Revision is no longer active")
    question = json.loads(row[0])
    return dict(question=question, evidence=RepositoryEvidence(config.WORKSPACE_ROOT).inspect(question))


class PilotDecision(BaseModel):
    decision: Literal["approve", "reject"]
    evidence: str = Field(min_length=1, max_length=4000)


@router.post("/pilot/{digest}")
def review_pilot_question(digest: str, body: PilotDecision, user: User = Depends(reviewer)):
    if not body.evidence.strip():
        raise HTTPException(422, "Enter validation evidence")
    with closing(review_connection()) as conn:
        try:
            decide(conn, digest, user.id, body.evidence, body.decision == "approve", pending_only=True)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
    return dict(digest=digest, decision=body.decision)


@router.get("/questions")
def published_questions(stack: str = "", q: str = "", topic: str = "", level: str = "",
                        objective: str = "", role: str = "", concept: str = "", after: str = "",
                        limit: int = Query(20, ge=1, le=100)):
    path = config.DATA_DIR / "knowledge.db"
    if not path.exists():
        return {"items": [], "next": None}
    conditions = ["1=1"]
    params = []
    for field, value in (("stack", stack), ("topic", topic), ("level", level), ("objective", objective)):
        if value:
            conditions.append(f"json_extract(payload,'$.{field}') = ?")
            params.append(value)
    if q:
        conditions.append("instr(lower(json_extract(payload,'$.title')), lower(?)) > 0")
        params.append(q)
    if role:
        conditions.append("EXISTS (SELECT 1 FROM json_each(payload,'$.roles') WHERE value=?)")
        params.append(role)
    if concept:
        conditions.append("EXISTS (SELECT 1 FROM json_each(concepts) WHERE json_extract(value,'$[1]')=?)")
        params.append(concept)
    # Pick a stable representative among matching aliases before applying the page cursor.
    sql = ("WITH matches AS (SELECT qid,payload,row_number() OVER (PARTITION BY cluster ORDER BY qid) AS pos "
           "FROM published WHERE " + " AND ".join(conditions) + ") "
           "SELECT payload FROM matches WHERE pos=1 AND qid>? ORDER BY qid LIMIT ?")
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        items = [json.loads(row[0]) for row in conn.execute(sql, [*params, after, limit + 1])]
    return {"items": items[:limit], "next": items[limit - 1]["id"] if len(items) > limit else None}
