from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Alert
from app.db.session import get_db
from app.schemas import AlertDetail, AlertOut

router = APIRouter()


@router.get("/alerts", response_model=list[AlertOut])
def list_alerts(
    severity: str | None = None,
    label: str | None = None,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    query = select(Alert).order_by(Alert.id.desc()).limit(limit)  # newest first
    if severity:
        query = query.where(Alert.severity == severity)
    if label:
        query = query.where(Alert.label == label)
    return db.scalars(query).all()


@router.get("/alerts/{alert_id}", response_model=AlertDetail)
def get_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.get(Alert, alert_id)
    if alert is None:
        raise HTTPException(404, "Alert not found")
    flow = alert.flow
    return AlertDetail(
        **AlertOut.model_validate(alert).model_dump(),
        confidence=flow.prediction.confidence,
        src_ip=flow.src_ip, dst_ip=flow.dst_ip,
        src_port=flow.src_port, dst_port=flow.dst_port,
        explanation=alert.explanation,
    )
