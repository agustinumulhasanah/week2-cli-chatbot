
"""
Pydantic models for conversation messages and the saved transcript file.
Using Pydantic here (per Week 1 skills) gives us validation and a clean
.model_dump_json() for the /save command, instead of hand-rolled dicts.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


class Message(BaseModel):
    """A single turn in the conversation."""
    role: Literal["user", "assistant"]
    content: str


class UsageTotals(BaseModel):
    """Running token/cost totals for the whole session."""
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost_usd: float = 0.0


class Transcript(BaseModel):
    """Everything the /save command writes to disk."""
    model: str
    system_prompt: str
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    saved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    messages: list[Message] = Field(default_factory=list)
    usage: UsageTotals = Field(default_factory=UsageTotals)


class Task(BaseModel):
    """A single task within a project."""
    status: Literal["Not Started", "In Progress", "Done", "Blocked"]
    stakeholder: list[str] = Field(default_factory=list)
    challenge: list[str] = Field(default_factory=list)
    progress_percentage: float
    keterangan: str


class Project(BaseModel):
    """A single IT project tracked by the PMO."""
    status: Literal["In Progress", "Done", "Delay", "On Hold", "Completed"]
    tasks: list[Task] = Field(default_factory=list)
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    saved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    name: str
    target_end: datetime
    budget: float = 0.0
    real_cost: float = 0.0