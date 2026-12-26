"""Database tables: every flow has one prediction and at most one alert."""
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def now():
    return datetime.now(timezone.utc)


class Flow(Base):
    __tablename__ = "flows"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    # Unknown for replayed dataset rows; filled in by live capture.
    src_ip: Mapped[str | None]
    dst_ip: Mapped[str | None]
    src_port: Mapped[int | None]
    dst_port: Mapped[int | None]
    features: Mapped[dict] = mapped_column(JSON)

    prediction: Mapped["Prediction"] = relationship(back_populates="flow")


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(primary_key=True)
    flow_id: Mapped[int] = mapped_column(ForeignKey("flows.id"), unique=True)
    label: Mapped[str] = mapped_column(index=True)
    confidence: Mapped[float]
    anomaly_score: Mapped[float]
    is_anomaly: Mapped[bool]

    flow: Mapped[Flow] = relationship(back_populates="prediction")


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True)
    flow_id: Mapped[int] = mapped_column(ForeignKey("flows.id"), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    severity: Mapped[str] = mapped_column(index=True)  # "high" or "low"
    label: Mapped[str] = mapped_column(index=True)  # attack class, or "Anomaly"
    explanation: Mapped[list] = mapped_column(JSON)  # top SHAP features

    flow: Mapped[Flow] = relationship()
