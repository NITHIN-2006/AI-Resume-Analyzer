import { useState } from "react";
import { X, Loader2 } from "lucide-react";
import api from "../lib/api";

export default function StartInterviewModal({ onClose, onStarted }) {
  const [form, setForm] = useState({
    job_title: "",
    years_of_experience: 1,
    job_description: "",
    difficulty: "Medium",
    total_questions: 5,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm({ ...form, [name]: name === "years_of_experience" || name === "total_questions" ? Number(value) : value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (form.job_description.trim().length < 10) {
      setError("Please add a fuller job description.");
      return;
    }

    setLoading(true);
    try {
      const res = await api.post("/interview/start", form);
      onStarted(res.data.data.interview_id);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to start interview.");
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-ink/40 backdrop-blur-sm flex items-center justify-center px-4 z-50">
      <div className="glass-card w-full max-w-lg p-8 relative max-h-[90vh] overflow-y-auto">
        <button
          onClick={onClose}
          className="absolute top-6 right-6 text-muted hover:text-ink transition-colors"
        >
          <X className="w-5 h-5" />
        </button>

        <h2 className="text-xl font-semibold text-ink mb-1">Start a mock interview</h2>
        <p className="text-sm text-muted mb-6">This generates questions live — the first one can take a minute.</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="text-sm font-medium text-ink mb-1.5 block">Job title</label>
            <input
              type="text"
              name="job_title"
              required
              minLength={2}
              value={form.job_title}
              onChange={handleChange}
              placeholder="e.g. Backend Developer"
              className="input-field"
            />
          </div>

          <div>
            <label className="text-sm font-medium text-ink mb-1.5 block">Years of experience</label>
            <input
              type="number"
              name="years_of_experience"
              required
              min={0}
              max={50}
              value={form.years_of_experience}
              onChange={handleChange}
              className="input-field"
            />
          </div>

          <div>
            <label className="text-sm font-medium text-ink mb-1.5 block">Job description</label>
            <textarea
              name="job_description"
              required
              rows={4}
              value={form.job_description}
              onChange={handleChange}
              placeholder="Paste the job description..."
              className="input-field resize-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-sm font-medium text-ink mb-1.5 block">Difficulty</label>
              <select name="difficulty" value={form.difficulty} onChange={handleChange} className="input-field">
                <option>Easy</option>
                <option>Medium</option>
                <option>Hard</option>
              </select>
            </div>
            <div>
              <label className="text-sm font-medium text-ink mb-1.5 block">Questions</label>
              <input
                type="number"
                name="total_questions"
                min={1}
                max={20}
                value={form.total_questions}
                onChange={handleChange}
                className="input-field"
              />
            </div>
          </div>

          {error && <p className="text-sm text-red-600">{error}</p>}

          <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2">
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Starting...
              </>
            ) : (
              "Start interview"
            )}
          </button>
        </form>
      </div>
    </div>
  );
}