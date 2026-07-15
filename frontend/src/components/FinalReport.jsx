import { RadialBarChart, RadialBar, ResponsiveContainer } from "recharts";

const metrics = [
  { key: "technical_skills", label: "Technical Skills" },
  { key: "communication", label: "Communication" },
  { key: "confidence", label: "Confidence" },
  { key: "problem_solving", label: "Problem Solving" },
  { key: "leadership", label: "Leadership" },
  { key: "behavioral", label: "Behavioral" },
];

const recommendationColors = {
  "Strong Yes": "text-sage-dark bg-sage/15",
  Yes: "text-sage-dark bg-sage/15",
  Maybe: "text-amber-700 bg-amber-100",
  No: "text-red-600 bg-red-50",
};

export default function FinalReport({ report }) {
  return (
    <div className="space-y-6">
      {/* Overall score */}
      <div className="glass-card p-6 flex items-center gap-6">
        <div className="w-24 h-24 shrink-0">
          <ResponsiveContainer width="100%" height="100%">
            <RadialBarChart
              cx="50%"
              cy="50%"
              innerRadius="70%"
              outerRadius="100%"
              data={[{ value: report.overall_score, fill: "#6B7A5E" }]}
              startAngle={90}
              endAngle={-270}
            >
              <RadialBar background={{ fill: "#1A1A1810" }} dataKey="value" cornerRadius={8} />
            </RadialBarChart>
          </ResponsiveContainer>
        </div>
        <div>
          <p className="text-3xl font-semibold text-ink">{report.overall_score}/100</p>
          <span className={`inline-block text-xs font-medium px-3 py-1 rounded-full mt-2 ${
            recommendationColors[report.hiring_recommendation] || "bg-ink/5 text-ink"
          }`}>
            {report.hiring_recommendation}
          </span>
        </div>
      </div>

      {/* Metric breakdown */}
      <div className="glass-card p-6">
        <h3 className="font-semibold text-ink mb-4">Performance breakdown</h3>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          {metrics.map(({ key, label }) => (
            <div key={key}>
              <div className="flex justify-between text-sm mb-1.5">
                <span className="text-ink/80">{label}</span>
                <span className="text-muted">{report[key]}%</span>
              </div>
              <div className="h-1.5 bg-white/50 rounded-full overflow-hidden">
                <div
                  className="h-full bg-sage rounded-full transition-all duration-500"
                  style={{ width: `${report[key]}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <h3 className="font-semibold text-ink mb-3">Strong topics</h3>
          <div className="flex flex-wrap gap-2">
            {report.strong_topics?.map((t, i) => (
              <span key={i} className="text-xs px-3 py-1 rounded-full bg-sage/15 text-sage-dark">
                {t}
              </span>
            ))}
          </div>
        </div>
        <div className="glass-card p-6">
          <h3 className="font-semibold text-ink mb-3">Weak topics</h3>
          <div className="flex flex-wrap gap-2">
            {report.weak_topics?.map((t, i) => (
              <span key={i} className="text-xs px-3 py-1 rounded-full bg-red-50 text-red-600">
                {t}
              </span>
            ))}
          </div>
        </div>
      </div>

      <div className="glass-card p-6">
        <h3 className="font-semibold text-ink mb-3">Knowledge gaps</h3>
        <ul className="space-y-2">
          {report.knowledge_gaps?.map((g, i) => (
            <li key={i} className="text-sm text-ink/80 flex gap-2">
              <span className="text-red-500">−</span> {g}
            </li>
          ))}
        </ul>
      </div>

      <div className="glass-card p-6">
        <h3 className="font-semibold text-ink mb-3">Recommended learning resources</h3>
        <ul className="space-y-2">
          {report.learning_resources?.map((r, i) => (
            <li key={i} className="text-sm text-ink/80 flex gap-2">
              <span className="text-sage-dark">→</span> {r}
            </li>
          ))}
        </ul>
      </div>

      <div className="glass-card p-5 text-center">
        <p className="text-sm text-muted">
          Suggested next difficulty: <span className="font-medium text-ink">{report.next_difficulty_recommendation}</span>
        </p>
      </div>
    </div>
  );
}