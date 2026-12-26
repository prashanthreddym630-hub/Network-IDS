import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function ClassChart({ flows, classes }) {
  const data = classes.map((name) => ({
    name,
    flows: flows.filter((f) => f.predicted === name).length,
  }));

  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data}>
        <CartesianGrid vertical={false} stroke="var(--grid)" />
        <XAxis dataKey="name" tick={{ fill: "var(--muted)", fontSize: 12 }} />
        <YAxis tick={{ fill: "var(--muted)", fontSize: 12 }} />
        <Tooltip
          cursor={{ fill: "var(--grid)", opacity: 0.4 }}
          contentStyle={{ background: "var(--surface)", border: "1px solid var(--grid)" }}
        />
        <Bar dataKey="flows" fill="var(--blue)" radius={[4, 4, 0, 0]} maxBarSize={48} />
      </BarChart>
    </ResponsiveContainer>
  );
}
