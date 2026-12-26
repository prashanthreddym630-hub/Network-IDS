import { useEffect, useState } from "react";
import { CLASSES, getFlows } from "../services/api.js";
import ClassChart from "../components/ClassChart.jsx";
import AlertTable from "../components/AlertTable.jsx";
import AlertDetail from "../components/AlertDetail.jsx";

export default function Dashboard() {
  const [flows, setFlows] = useState([]);
  const [filter, setFilter] = useState("All");
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    getFlows().then(setFlows);
  }, []);

  // An alert is a flow either model finds suspicious.
  const alerts = flows.filter((f) => f.predicted !== "Benign" || f.anomaly);
  const shown = alerts.filter((f) => filter === "All" || f.predicted === filter);
  const correct = flows.filter((f) => f.predicted === f.actual).length;

  const tiles = [
    ["Flows checked", flows.length],
    ["Alerts", alerts.length],
    ["Predicted correctly", `${correct} of ${flows.length}`],
  ];

  return (
    <main>
      <h1>Intrusion Detection Dashboard</h1>
      <p className="note">
        Sample data: real model results on a hand-balanced set of CICIDS2017 test flows. Not live
        traffic, and not the real mix of attacks.
      </p>

      <div className="tiles">
        {tiles.map(([label, value]) => (
          <div className="card" key={label}>
            <div className="muted">{label}</div>
            <div className="big">{value}</div>
          </div>
        ))}
      </div>

      <section className="card">
        <h2>Flows by predicted class</h2>
        <ClassChart flows={flows} classes={CLASSES} />
      </section>

      <div className="columns">
        <section className="card">
          <h2>Alerts</h2>
          <label>
            Class{" "}
            <select value={filter} onChange={(e) => setFilter(e.target.value)}>
              {["All", ...CLASSES].map((c) => (
                <option key={c}>{c}</option>
              ))}
            </select>
          </label>
          <AlertTable alerts={shown} selected={selected} onSelect={setSelected} />
        </section>
        <section className="card">
          <h2>Alert detail</h2>
          <AlertDetail flow={selected} />
        </section>
      </div>
    </main>
  );
}
