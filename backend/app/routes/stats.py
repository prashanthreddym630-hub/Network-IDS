from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import Alert, Prediction
from app.db.session import get_db
from app.schemas import Stats

router = APIRouter()


def count_by(db, column):
    return dict(db.execute(select(column, func.count()).group_by(column)).all())


@router.get("/stats", response_model=Stats)
def stats(db: Session = Depends(get_db)):
    by_label = count_by(db, Prediction.label)
    by_severity = count_by(db, Alert.severity)
    return Stats(
        total_flows=sum(by_label.values()),
        total_alerts=sum(by_severity.values()),
        flows_by_label=by_label,
        alerts_by_severity=by_severity,
    )
