import { BarChart, Bar, ResponsiveContainer } from "recharts";

const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export default function BarStat({ data, label = "Resumes analyzed" }) {
  const chartData = days.map((day, i) => ({ day, value: data?.[i] ?? 0 }));

  return (
    <div className="glass-card p-5 flex-1 min-w-[220px]">
      <p className="text-sm text-muted mb-3">{label}</p>
      <div className="h-20">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} barGap={4}>
            <Bar dataKey="value" fill="#6B7A5E" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
      <div className="flex justify-between mt-2 text-[10px] text-muted">
        {days.map((d) => (
          <span key={d}>{d[0]}</span>
        ))}
      </div>
    </div>
  );
}