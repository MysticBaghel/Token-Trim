"""Persist only the public summary and a separate private lead."""

import base64
import hashlib
import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app.logic import get_engine
from app.logic.planner import comparison_report, optimize
from app.mail import deliver, missing, origin
from app.schemas.workload import Workload

router = APIRouter()


@contextmanager
def database():
    url = os.getenv("DATABASE_URL")
    if url:
        import psycopg

        db = psycopg.connect(url, connect_timeout=5)
    else:
        db = sqlite3.connect(os.getenv("TOKEN_TRIM_DB", "token-trim.sqlite3"), timeout=5)
    try:
        with db:

            def execute(query, args=()):
                return db.execute(query.replace("?", "%s") if url else query, args)

            execute("CREATE TABLE IF NOT EXISTS quotas (key TEXT PRIMARY KEY, n INTEGER NOT NULL)")
            execute("CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, body TEXT NOT NULL)")
            execute(
                "CREATE TABLE IF NOT EXISTS leads (report TEXT PRIMARY KEY, body TEXT NOT NULL)"
            )
            yield execute
    finally:
        db.close()


def reserve(request: Request, kind: str):
    now = datetime.now(timezone.utc)
    ip = request.client.host if request.client else "unknown"
    digest = hashlib.sha256((str(now.date()) + ip).encode()).hexdigest()
    buckets = [(f"{kind}:{now:%Y%m%d%H}:{digest}", 10 if kind == "ai" else 5)]
    if kind == "ai":
        buckets.append((f"ai:{now.date()}", 100))
    else:
        buckets.append((f"{kind}:{now.date()}", 500))
    with database() as sql:
        for key, limit in buckets:
            n = sql(
                "INSERT INTO quotas(key,n) VALUES(?,1)"
                " ON CONFLICT(key) DO UPDATE SET n=quotas.n+1 RETURNING n",
                (key,),
            ).fetchone()[0]
            if n > limit:
                raise HTTPException(
                    429, "Request limit reached. Manual calculation remains available."
                )


class Contact(BaseModel):
    email: str | None = Field(
        default=None, max_length=254, pattern=r"^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$"
    )
    company: str = Field(default="", max_length=120)
    role: str = Field(default="", max_length=80)
    spend: str = Field(default="", max_length=50)
    alerts: bool = False


class Save(Contact):
    selected: str | None = Field(default=None, max_length=140)
    workload: Workload


class Delivery(Contact):
    token: str = Field(pattern=r"^[a-zA-Z0-9_-]{43}$")
    email: str = Field(max_length=254, pattern=r"^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$")


def public_id(token: str) -> str:
    # The public ID cannot be used to recover the private email permission.
    return base64.urlsafe_b64encode(hashlib.sha256(token.encode()).digest()[:18]).decode()


@router.get("/api/v2/sharing")
def sharing():
    return {"email_available": not missing()}


@router.post("/api/v2/reports/{rid}/email")
def email_report(rid: str, data: Delivery, request: Request):
    if public_id(data.token) != rid:
        raise HTTPException(403, "Create your own report to request an email.")
    if missing():
        raise HTTPException(503, "Email is unavailable. Copy the report link instead.")
    reserve(request, "email")
    public = report(rid)
    with database() as sql:
        sql(
            "INSERT INTO leads VALUES(?,?) ON CONFLICT(report) DO NOTHING",
            (rid, data.model_dump_json(exclude={"token"})),
        )
        lead = sql("SELECT body FROM leads WHERE report=?", (rid,)).fetchone()
        if json.loads(lead[0])["email"] != data.email:
            raise HTTPException(409, "This link already has a recipient. Create a new report.")
    return {"email_status": deliver(data.email, rid, public)}


@router.post("/api/v2/reports")
@router.post("/api/v1/reports")
def save(data: Save, request: Request):
    reserve(request, "save")
    try:
        run = optimize if request.url.path.endswith("/v2/reports") else get_engine().optimize
        result = (
            comparison_report(data.workload, data.selected)
            if data.selected is not None
            else run(data.workload)
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    token = secrets.token_urlsafe(32)
    rid = public_id(token)
    public = {
        k: result[k]
        for k in ["baseline", "optimized", "monthly_savings", "annual_savings", "registry_version"]
    }
    public["baseline_source"] = (
        "reported" if data.selected is not None and data.workload.lines[0].monthly_spend is not None
        else "estimated"
    )
    public["created_at"] = datetime.now(timezone.utc).isoformat()
    public["lines"] = [
        dict(
            model_id=r["model_id"],
            task=r["task"],
            monthly_requests=line.monthly_requests,
            input_tokens=line.input_tokens,
            output_tokens=line.output_tokens,
            quality=line.quality,
            selected=data.selected or None,
            recommendation=r["recommendation"],
            optimized=r["optimized"],
            baseline=r["baseline"],
        )
        for line, r in zip(data.workload.lines, result["lines"])
    ]
    with database() as sql:
        sql("INSERT INTO reports VALUES(?,?)", (rid, json.dumps(public, default=str)))
        if data.email:
            sql("INSERT INTO leads VALUES(?,?)", (rid, data.model_dump_json(exclude={"workload"})))
    status = deliver(data.email, rid, public) if data.email else "not_requested"
    return dict(
        id=rid,
        token=token,
        email_sent=status == "accepted",
        email_status=status,
        url=f"{origin()}/report/{rid}" if origin() else None,
    )


@router.get("/api/v1/reports/{rid}")
def report(rid: str):
    with database() as sql:
        row = sql("SELECT body FROM reports WHERE id=?", (rid,)).fetchone()
    if not row:
        raise HTTPException(404, "Report not found")
    return json.loads(row[0])
