## 1. Problem
Signature-based tools miss unknown attack variants. This system classifies network flows with ML and alerts on malicious traffic.

## 2. Scope
In scope: flow-based detection, near real-time alerts, dashboard, explainability.
Out of scope: blocking traffic, decrypting payloads, production-scale throughput.

## 3. Functional requirements
- FR1: Capture traffic with tcpdump into rotating PCAP files (60 s)
- FR2: Convert PCAPs to flow features with CICFlowMeter
- FR3: Classify each flow: Benign, DoS/DDoS, PortScan, Brute Force, Botnet, Web Attack
- FR4: Flag anomalies with a model trained on benign traffic only
- FR5: Store flows, predictions and alerts in PostgreSQL
- FR6: REST API for predictions, alerts and stats; WebSocket for live alerts
- FR7: Dashboard with live alert table, traffic charts and alert detail
- FR8: Show SHAP feature contributions for each alert
- FR9: Replay mode that sends dataset rows to the API without live capture

## 4. Non-functional requirements
- Alert visible within 90 s of the flow ending
- Targets: macro F1 >= 0.90, false-positive rate <= 1%
- One-command start with Docker Compose
- Secrets only in .env
- Unit tests for preprocessing and API

## 5. Stack
- ML: Python 3.11, pandas, scikit-learn, XGBoost, SHAP
- Backend: FastAPI, SQLAlchemy, PostgreSQL
- Frontend: React (Vite), Recharts
- Capture: tcpdump, CICFlowMeter
- Lab: Kali (attacker) and Ubuntu (target) VMs on an isolated network

## 6. Architecture
Traffic -> tcpdump -> CICFlowMeter -> FastAPI (model) -> PostgreSQL -> WebSocket -> React

## 7. Data
- CICIDS2017, preferably a corrected version
- Training and live features must come from the same CICFlowMeter version
- Drop identifier columns (flow ID, IPs, timestamp) before training
- Handle NaN, infinity, duplicates and class imbalance

## 8. Evaluation
Per-class precision, recall, F1, confusion matrix, false-positive rate.
Compare Random Forest, XGBoost and the anomaly model, then test on own lab traffic.

## 9. Phases
1. Data preprocessing and model training (ml/)
2. Backend API, database, replay mode (backend/)
3. Dashboard (frontend/)
4. Live capture (capture/)
5. Docker Compose, tests, report

## 10. Safety
Run attacks only inside the isolated lab.