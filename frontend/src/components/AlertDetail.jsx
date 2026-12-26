import { Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function AlertDetail({ flow }) {
  if (!flow) return <p className="muted">Click an alert to see why it was raised.</p>;

  return (
    <>
      <p>
        Flow #{flow.id}: predicted <b>{flow.predicted}</b>, actually <b>{flow.actual}</b>
      </p>
      <p className="muted">
        SHAP: <span className="key blue" /> pushed towards {flow.predicted}{" "}
        <span className="key red" /> pushed against it
      </p>
      <ResponsiveContainer width="100%" height={240}>
        <BarChart data={flow.contributions} layout="vertical">
          <XAxis type="number" tick={{ fill: "var(--muted)", fontSize: 12 }} />
          <YAxis
            type="category"
            dataKey="feature"
            width={170}
            tick={{ fill: "var(--muted)", fontSize: 12 }}
          />
          <Tooltip
            cursor={{ fill: "var(--grid)", opacity: 0.4 }}
            contentStyle={{ background: "var(--surface)", border: "1px solid var(--grid)" }}
            formatter={(value, _name, item) => [
              `${value.toFixed(3)} (feature value ${item.payload.value.toPrecision(6)})`,
              "contribution",
            ]}
          />
          <Bar dataKey="contribution" maxBarSize={24}>
            {flow.contributions.map((c) => (
              <Cell key={c.feature} fill={c.contribution > 0 ? "var(--blue)" : "var(--red)"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </>
  );
}
