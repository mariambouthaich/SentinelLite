from datetime import datetime

from sqlalchemy import DateTime, Index, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("ix_events_timestamp", "timestamp"),
        Index("ix_events_username", "username"),
        Index("ix_events_source_ip", "source_ip"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    source_ip: Mapped[str] = mapped_column(String(45))
    username: Mapped[str] = mapped_column(String(64))
    event_type: Mapped[str] = mapped_column(String(32))
    status: Mapped[str] = mapped_column(String(16))
    source: Mapped[str] = mapped_column(String(64))
    # "metadata" est un nom réservé par SQLAlchemy : l'attribut Python s'appelle "extra".
    extra: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)
    fingerprint: Mapped[str] = mapped_column(String(64), unique=True)  # détection des doublons
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
