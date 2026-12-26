from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app import websocket
from app.db.models import Alert, Flow, Prediction
from app.db.session import get_db
from app.schemas import AlertOut, PredictionOut, PredictRequest
from app.services.alerting import alert_for

router = APIRouter()


@router.post("/predict", response_model=list[PredictionOut])
def predict(
    body: PredictRequest,
    request: Request,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
):
    detector = request.app.state.detector
    for number, flow in enumerate(body.flows):
        missing = [f for f in detector.features if f not in flow.features]
        if missing:
            raise HTTPException(422, f"Flow {number} is missing features: {missing[:5]}")

    table = detector.to_table([flow.features for flow in body.flows])
    results, new_alerts = [], []

    for number, (item, result) in enumerate(zip(body.flows, detector.predict(table))):
        flow = Flow(**item.model_dump())
        flow.prediction = Prediction(**result)
        db.add(flow)
        db.flush()  # gives the flow its id

        alert = None
        if decision := alert_for(result):
            severity, label = decision
            row = table.iloc[[number]]
            explain = detector.explain_attack if severity == "high" else detector.explain_anomaly
            alert = Alert(flow_id=flow.id, severity=severity, label=label,
                          explanation=explain(row))
            db.add(alert)
            db.flush()
            new_alerts.append(AlertOut.model_validate(alert).model_dump(mode="json"))

        results.append(PredictionOut(
            flow_id=flow.id, label=result["label"], confidence=result["confidence"],
            is_anomaly=result["is_anomaly"], alert_id=alert.id if alert else None,
        ))

    db.commit()
    # Send only after saving, so a dashboard can immediately ask for details.
    background.add_task(websocket.broadcast, new_alerts)
    return results
