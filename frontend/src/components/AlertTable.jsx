export default function AlertTable({ alerts, selected, onSelect }) {
  if (alerts.length === 0) return <p className="muted">No alerts for this class.</p>;

  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            <th>Flow</th>
            <th>Predicted</th>
            <th>Confidence</th>
            <th>Anomaly</th>
          </tr>
        </thead>
        <tbody>
          {alerts.map((f) => (
            <tr
              key={f.id}
              tabIndex={0}
              className={selected?.id === f.id ? "selected" : ""}
              onClick={() => onSelect(f)}
              onKeyDown={(e) => e.key === "Enter" && onSelect(f)}
            >
              <td>#{f.id}</td>
              <td>{f.predicted}</td>
              <td>{(f.confidence * 100).toFixed(1)}%</td>
              <td>{f.anomaly ? "⚠ Unusual" : "–"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
