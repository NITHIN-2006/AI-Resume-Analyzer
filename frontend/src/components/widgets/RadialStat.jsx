import { RadialBarChart, RadialBar } from "recharts";

export default function RadialStat({ percent = 0, label = "Average ATS score" }) {
  const data = [{ value: percent, fill: "#6B7A5E" }];

  return (
    <div className="glass-card p-5 flex-1 min-w-[220px] flex items-center gap-4">
      <RadialBarChart
        width={90}
        height={90}
        cx={45}
        cy={45}
        innerRadius={30}
        outerRadius={42}
        barSize={8}
        data={data}
        startAngle={90}
        endAngle={-270}
      >
        <RadialBar background={{ fill: "#1A1A1810" }} dataKey="value" cornerRadius={8} />
      </RadialBarChart>
      <div>
        <p className="text-2xl font-semibold text-ink">{percent}%</p>
        <p className="text-sm text-muted">{label}</p>
      </div>
    </div>
  );
}