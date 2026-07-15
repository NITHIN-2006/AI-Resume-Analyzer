// src/components/InterviewCard.jsx
import { MessageSquare, Calendar } from "lucide-react";

export default function InterviewCard({ jobTitle, status, date, difficulty }) {
  const statusStyles = {
    completed: "bg-sage/15 text-sage-dark",
    in_progress: "bg-amber-100 text-amber-700",
  };

  return (
    <div className="glass-card p-5 hover:shadow-glass-hover transition-shadow duration-200 cursor-pointer">
      <div className="flex items-start justify-between mb-3">
        <div className="w-9 h-9 rounded-lg bg-ink/5 flex items-center justify-center">
          <MessageSquare className="w-4 h-4 text-ink/70" />
        </div>
        <span className={`text-xs font-medium px-2 py-1 rounded-full ${statusStyles[status] || ""}`}>
          {status === "completed" ? "Completed" : "In progress"}
        </span>
      </div>
      <p className="font-medium text-ink text-sm truncate">{jobTitle}</p>
      <div className="flex items-center justify-between mt-2">
        <div className="flex items-center gap-1.5 text-xs text-muted">
          <Calendar className="w-3 h-3" />
          {date}
        </div>
        <span className="text-xs text-muted">{difficulty}</span>
      </div>
    </div>
  );
}