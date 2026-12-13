import ipaddress
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

EventType = Literal["login_success", "login_failed", "logout", "file_access", "password_change"]


class EventIn(BaseModel):
    """Un événement normalisé, validé avant tout enregistrement."""

    timestamp: datetime
    source_ip: str = Field(max_length=45)
    username: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9._@-]+$")
    event_type: EventType
    status: Literal["success", "failure"]
    source: str = Field(default="import", min_length=1, max_length=64)

    @field_validator("timestamp", mode="before")
    @classmethod
    def only_iso_text(cls, value):
        if not isinstance(value, (str, datetime)) or (isinstance(value, str) and value.isdigit()):
            raise ValueError("date ISO 8601 attendue")
        return value

    @field_validator("timestamp")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("le fuseau horaire est obligatoire (ex. suffixe Z)")
        if not 2000 <= value.year <= 2100:
            raise ValueError("année hors limites")
        return value.astimezone(timezone.utc)

    @field_validator("source_ip")
    @classmethod
    def valid_ip(cls, value: str) -> str:
        return str(ipaddress.ip_address(value.strip()))


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    timestamp: datetime
    source_ip: str
    username: str
    event_type: str
    status: str
    source: str


class EventPage(BaseModel):
    items: list[EventOut]
    total: int
    page: int
    page_size: int


class RowError(BaseModel):
    line: int
    message: str


class ImportReport(BaseModel):
    total_rows: int
    imported: int
    duplicates: int
    invalid: int
    errors: list[RowError]
