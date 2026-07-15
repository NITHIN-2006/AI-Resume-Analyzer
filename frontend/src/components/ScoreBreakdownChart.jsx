import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Cell } from "recharts";

const categoryLabels = {
  keyword_match: "Keyword Match",
  grammar: "Grammar",
  formatting: "Formatting",
  projects: "Projects",
  experience: "Experience",
  education: "Education",
  action_verbs: "Action Verbs",
  achievements: "Achievements",
};

export default function ScoreBreakdownChart({ breakdown }) {
  const data = Object.entries(breakdown || {}).map(([key, val]) => ({
    name: categoryLabels[key] || key,
    percent: Math.round((val.score / val.max) * 100),
    detail: val.detail,
  }));

  return (
    <div className="h-64">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ left: 20, right: 20 }}>
          <XAxis type="number" domain={[0, 100]} hide />
          <YAxis
            type="category"
            dataKey="name"
            width={110}
            tick={{ fontSize: 12, fill: "#8A8778" }}
            axisLine={false}
            tickLine={false}
          />
          <Bar dataKey="percent" radius={[0, 8, 8, 0]} barSize={16}>
            {data.map((entry, i) => (
              <Cell
                key={i}
                fill={entry.percent >= 70 ? "#6B7A5E" : entry.percent >= 40 ? "#D4A574" : "#C97064"}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}