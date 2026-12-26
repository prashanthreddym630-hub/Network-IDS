"""The shape of data coming into and going out of the API."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat


class FlowIn(BaseModel):
    features: dict[str, FiniteFloat]
    src_ip: str | None = None
    dst_ip: str | None = None
    src_port: int | None = Field(None, ge=0, le=65535)
    dst_port: int | None = Field(None, ge=0, le=65535)


class PredictRequest(BaseModel):
    flows: list[FlowIn] = Field(min_length=1, max_length=500)


class PredictionOut(BaseModel):
    flow_id: int
    label: str
    confidence: float
    is_anomaly: bool
    alert_id: int | None


class Contribution(BaseModel):
    feature: str
    value: float
    contribution: float


class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    flow_id: int
    created_at: datetime
    severity: str
    label: str


class AlertDetail(AlertOut):
    confidence: float
    src_ip: str | None
    dst_ip: str | None
    src_port: int | None
    dst_port: int | None
    explanation: list[Contribution]


class Stats(BaseModel):
    total_flows: int
    total_alerts: int
    flows_by_label: dict[str, int]
    alerts_by_severity: dict[str, int]
