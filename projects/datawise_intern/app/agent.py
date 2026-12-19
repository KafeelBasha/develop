"""Internship finder: two-stage ADK pipeline (search -> structure).

ADK cannot combine the built-in `google_search` tool with `output_schema`
on one agent, so we chain two agents through session state.
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from dateutil.relativedelta import relativedelta
from google.adk.agents import Agent, SequentialAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import google_search
from google.genai import types
from pydantic import BaseModel, Field, HttpUrl, ValidationError

log = logging.getLogger("internship_agent")
CFG = yaml.safe_load((Path(__file__).parent.parent / "config.yaml").read_text())
APP_NAME = CFG["app_url_slug"]


# ---------- Schema ----------
class Opportunity(BaseModel):
    title: str
    organization: str
    kind: Literal["internship", "project"]
    location: str
    duration_months: float | None = Field(None, description="Duration in months; null if unknown")
    posted_date: date | None = None
    deadline: date | None = None
    link: HttpUrl
    relevance_note: str = Field("", description="One line on why it fits the degree")


class OpportunityList(BaseModel):
    opportunities: list[Opportunity]


# ---------- Date window (today-3m .. today+3m) ----------
def date_window(today: date | None = None) -> tuple[date, date]:
    today = today or date.today()
    return (
        today - relativedelta(months=CFG["window_months_back"]),
        today + relativedelta(months=CFG["window_months_forward"]),
    )


# ---------- Agents ----------
# {placeholders} are resolved from session state at run time.
_SEARCH_INSTRUCTION = """
You find student internships and projects. Use Google Search.
Degree: {degree}
Location: {location}
Today: {today}. Only include listings POSTED or with a DEADLINE/START between
{window_start} and {window_end}. Maximum duration {max_months} months.
Prefer official company, university, government and reputable job-portal pages.
Run several queries (degree synonyms, city, 'internship', 'project', 'apply').
Never invent listings; every item needs a real URL you saw in results.
Output a plain-text list with: title, organization, type, location, duration,
posted date, deadline, URL, and why it fits the degree.
"""

_FORMAT_INSTRUCTION = """
Convert the research below into the required schema. Rules:
- Keep only items with a real http(s) URL present in the text.
- Dates as YYYY-MM-DD; use null when unknown. Do not guess.
- kind is 'internship' or 'project'. Max {max_results} items.
- Return an empty list if nothing valid.

Research:
{raw_results}
"""

search_agent = Agent(
    name="opportunity_searcher",
    model=CFG["models"]["search"],
    description="Searches the web for student internships/projects.",
    instruction=_SEARCH_INSTRUCTION,
    tools=[google_search],
    output_key="raw_results",
)

format_agent = Agent(
    name="opportunity_formatter",
    model=CFG["models"]["formatter"],
    description="Structures research into validated JSON.",
    instruction=_FORMAT_INSTRUCTION,
    output_schema=OpportunityList,
    output_key="structured",
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

root_agent = SequentialAgent(
    name="internship_finder_pipeline",
    sub_agents=[search_agent, format_agent],
)

_session_service = InMemorySessionService()
_runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=_session_service)


# ---------- Post-validation (deterministic guardrails) ----------
def _in_window(o: Opportunity, start: date, end: date) -> bool:
    dates = [d for d in (o.posted_date, o.deadline) if d]
    return any(start <= d <= end for d in dates) if dates else False


def validate(items: list[Opportunity], start: date, end: date) -> list[Opportunity]:
    seen, out = set(), []
    for o in items:
        key = str(o.link).rstrip("/").lower()
        if key in seen:
            continue
        if o.duration_months is not None and o.duration_months > CFG["max_duration_months"]:
            continue
        # Deadline already passed is useless to students
        if o.deadline and o.deadline < date.today():
            continue
        if not _in_window(o, start, end):
            continue
        seen.add(key)
        out.append(o)
    return out[: CFG["limits"]["max_results"]]


# ---------- Public API ----------
async def find_opportunities(degree: str, city: str = "", country: str = "") -> list[Opportunity]:
    degree, city = degree.strip(), city.strip()
    country = country.strip() or CFG["default_country"]
    today = date.today()
    start, end = date_window(today)
    location = f"{city}, {country}" if city else f"anywhere in {country}"

    session_id = uuid.uuid4().hex
    await _session_service.create_session(
        app_name=APP_NAME,
        user_id="student",
        session_id=session_id,
        state={
            "degree": degree or "any degree",
            "location": location,
            "today": today.isoformat(),
            "window_start": start.isoformat(),
            "window_end": end.isoformat(),
            "max_months": CFG["max_duration_months"],
            "max_results": CFG["limits"]["max_results"],
        },
    )
    msg = types.Content(
        role="user", parts=[types.Part(text=f"Find opportunities for {degree} in {location}")]
    )
    try:
        async for _ in _runner.run_async(user_id="student", session_id=session_id, new_message=msg):
            pass
        session = await _session_service.get_session(
            app_name=APP_NAME, user_id="student", session_id=session_id
        )
        raw = session.state.get("structured")
        data = json.loads(raw) if isinstance(raw, str) else (raw or {"opportunities": []})
        items = OpportunityList.model_validate(data).opportunities
    except (ValidationError, json.JSONDecodeError) as e:
        log.warning("Bad model output: %s", e)
        return []
    finally:
        await _session_service.delete_session(
            app_name=APP_NAME, user_id="student", session_id=session_id
        )
    return validate(items, start, end)
