"""
SQLAlchemy ORM models. Works against Postgres or MySQL - only the
DATABASE_URL driver string changes (see .env.example).
"""
from datetime import date, datetime, time

from sqlalchemy import JSON, Date, DateTime, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hcp_name: Mapped[str] = mapped_column(String(255), nullable=False)
    interaction_type: Mapped[str] = mapped_column(String(64), nullable=False)
    interaction_date: Mapped[date] = mapped_column(Date, nullable=False)
    interaction_time: Mapped[time | None] = mapped_column(Time, nullable=True)
    attendees: Mapped[list] = mapped_column(JSON, default=list)
    topics_discussed: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    materials_shared: Mapped[list] = mapped_column(JSON, default=list)
    samples_distributed: Mapped[list] = mapped_column(JSON, default=list)
    sentiment: Mapped[str | None] = mapped_column(String(32), nullable=True)
    outcomes: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    follow_up_actions: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
