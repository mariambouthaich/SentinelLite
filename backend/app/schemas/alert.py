from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.event import EventOut

Severity = Literal["low", "medium", "high"]
AlertStatus = Literal["new", "in_progress", "resolved"]


class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rule_id: str
    group_key: str
    severity: Severity
    reason: str
    status: AlertStatus
    occurred_at: datetime
    created_at: datetime


class AlertDetail(AlertOut):
    events: list[EventOut]


class AlertPage(BaseModel):
    items: list[AlertOut]
    total: int
    page: int
    page_size: int


class AlertPatch(BaseModel):
    status: AlertStatus


class RuleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str
    severity: Severity
    enabled: bool
    threshold_config: dict[str, int]


class RulePatch(BaseModel):
    enabled: bool | None = None
    threshold_config: dict[str, int] | None = Field(default=None, max_length=5)
