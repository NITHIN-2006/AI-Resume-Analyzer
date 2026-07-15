import { useState } from "react";
import { X, Loader2 } from "lucide-react";
import api from "../lib/api";

export default function AddEventModal({ onClose, onCreated }) {
  const [form, setForm] = useState({
    title: "",
    event_type: "goal",
    event_date: "",
    description: "",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await api.post("/planner/events", {
        ...form,
        event_date: new Date(form.event_date).toISOString(),
      });
      onCreated(res.data.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to create event.");
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-ink/40 backdrop-blur-sm flex items-center justify-center px-4 z-50">
      <div className="glass-card w-full max-w-md p-8 relative">
        <button onClick={onClose} className="absolute top-6 right-6 text-muted hover:text-ink transition-colors">
          <X className="w-5 h-5" />
        </button>

        <h2 className="text-xl font-semibold text-ink mb-6">Add to planner</h2>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="text-sm font-medium text-ink mb-1.5 block">Title</label>
            <input
              type="text"
              name="title"
              required
              value={form.title}
              onChange={handleChange}
              placeholder="e.g. Google onsite interview"
              className="input-field"
            />
          </div>

          <div>
            <label className="text-sm font-medium text-ink mb-1.5 block">Type</label>
            <select name="event_type" value={form.event_type} onChange={handleChange} className="input-field">
              <option value="goal">Goal</option>
              <option value="interview">Interview</option>
              <option value="custom">Custom</option>
            </select>
          </div>

          <div>
            <label className="text-sm font-medium text-ink mb-1.5 block">Date</label>
            <input
              type="date"
              name="event_date"
              required
              value={form.event_date}
              onChange={handleChange}
              className="input-field"
            />
          </div>

          <div>
            <label className="text-sm font-medium text-ink mb-1.5 block">Notes (optional)</label>
            <textarea
              name="description"
              rows={3}
              value={form.description}
              onChange={handleChange}
              className="input-field resize-none"
            />
          </div>

          {error && <p className="text-sm text-red-600">{error}</p>}

          <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2">
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : "Add event"}
          </button>
        </form>
      </div>
    </div>
  );
}