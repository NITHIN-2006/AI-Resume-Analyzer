// src/components/ResumeCard.jsx
import { FileText, Calendar } from "lucide-react";

export default function ResumeCard({ filename, score, date }) {
  const scoreColor = score >= 70 ? "text-sage-dark" : score >= 40 ? "text-amber-600" : "text-red-500";

  return (
    <div className="glass-card p-5 hover:shadow-glass-hover transition-shadow duration-200 cursor-pointer">
      <div className="flex items-start justify-between mb-3">
        <div className="w-9 h-9 rounded-lg bg-ink/5 flex items-center justify-center">
          <FileText className="w-4 h-4 text-ink/70" />
        </div>
        {score != null && (
          <span className={`text-sm font-semibold ${scoreColor}`}>{score}/100</span>
        )}
      </div>
      <p className="font-medium text-ink text-sm truncate">{filename}</p>
      <div className="flex items-center gap-1.5 text-xs text-muted mt-2">
        <Calendar className="w-3 h-3" />
        {date}
      </div>
    </div>
  );
}