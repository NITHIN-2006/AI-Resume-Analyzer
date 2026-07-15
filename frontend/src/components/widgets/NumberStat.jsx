import { ArrowRight } from "lucide-react";

export default function NumberStat({ value, label }) {
  return (
    <div className="glass-card p-5 flex-1 min-w-[180px] flex items-center justify-between">
      <div>
        <p className="text-2xl font-semibold text-ink">{value}</p>
        <p className="text-sm text-muted mt-1">{label}</p>
      </div>
      <ArrowRight className="w-4 h-4 text-muted" />
    </div>
  );
}