import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { ArrowLeft, Loader2, Sparkles } from "lucide-react";
import Sidebar from "../components/Sidebar";
import ScoreBreakdownChart from "../components/ScoreBreakdownChart";
import api from "../lib/api";

export default function ResumeDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [resume, setResume] = useState(null);
  const [loading, setLoading] = useState(true);
  const [jobDescription, setJobDescription] = useState("");
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState("");

  const loadResume = async () => {
    try {
      const res = await api.get(`/resume/${id}`);
      setResume(res.data.data);
    } catch (err) {
      setError("Failed to load resume");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadResume();
  }, [id]);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (jobDescription.trim().length < 10) {
      setError("Please paste a fuller job description (at least a sentence or two).");
      return;
    }

    setError("");
    setAnalyzing(true);

    const formData = new FormData();
    formData.append("resume_id", id);
    formData.append("job_description", jobDescription);

    try {
      const res = await api.post("/resume/analyze", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResume(res.data.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Analysis failed. Please try again.");
    } finally {
      setAnalyzing(false);
    }
  };

  if (loading) {
    return (
      <div className="flex min-h-screen">
        <Sidebar />
        <main className="flex-1 p-8 flex items-center justify-center">
          <Loader2 className="w-6 h-6 text-sage-dark animate-spin" />
        </main>
      </div>
    );
  }

  const analysis = resume?.analysis_result;

  return (
    <div className="flex min-h-screen">
      <Sidebar />

      <main className="flex-1 p-8 max-w-5xl">
        <button
          onClick={() => navigate("/resumes")}
          className="flex items-center gap-2 text-sm text-muted hover:text-ink mb-6 transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to resumes
        </button>

        <div className="mb-8">
          <h1 className="text-2xl font-semibold text-ink">{resume?.filename}</h1>
          <p className="text-muted text-sm mt-1">
            Uploaded {new Date(resume?.created_at).toLocaleDateString()}
          </p>
        </div>

        {!analysis ? (
          // ---------- Unanalyzed state: show JD input form ----------
          <div className="glass-card p-8 max-w-2xl">
            <div className="flex items-center gap-2 mb-4">
              <Sparkles className="w-5 h-5 text-sage-dark" />
              <h2 className="text-lg font-semibold text-ink">Run ATS Analysis</h2>
            </div>
            <p className="text-sm text-muted mb-5">
              Paste the job description you're targeting. Analysis runs locally and can take
              a couple of minutes.
            </p>

            <form onSubmit={handleAnalyze}>
              <textarea
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the job description here..."
                rows={8}
                className="input-field resize-none"
              />

              {error && <p className="text-sm text-red-600 mt-3">{error}</p>}

              <button type="submit" disabled={analyzing} className="btn-primary mt-4 flex items-center gap-2">
                {analyzing ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Analyzing... this can take a couple minutes
                  </>
                ) : (
                  "Analyze resume"
                )}
              </button>
            </form>
          </div>
        ) : (
          // ---------- Analyzed state: full results ----------
          <div className="space-y-6">
            {/* Score summary */}
            <div className="glass-card p-6 flex items-center gap-6">
              <div className="text-center shrink-0">
                <p className="text-4xl font-semibold text-ink">{analysis.ats_score}</p>
                <p className="text-xs text-muted mt-1">out of 100</p>
              </div>
              <div className="border-l border-white/60 pl-6 flex-1">
                <p className="text-sm text-ink leading-relaxed">{analysis.score_explanation}</p>
              </div>
            </div>

            {/* Score breakdown */}
            <div className="glass-card p-6">
              <h3 className="font-semibold text-ink mb-4">Score breakdown</h3>
              <ScoreBreakdownChart breakdown={analysis.score_breakdown} />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Strengths */}
              <div className="glass-card p-6">
                <h3 className="font-semibold text-ink mb-3">Strengths</h3>
                <ul className="space-y-2">
                  {analysis.strengths?.map((s, i) => (
                    <li key={i} className="text-sm text-ink/80 flex gap-2">
                      <span className="text-sage-dark">+</span> {s}
                    </li>
                  ))}
                </ul>
              </div>

              {/* Weaknesses */}
              <div className="glass-card p-6">
                <h3 className="font-semibold text-ink mb-3">Areas to improve</h3>
                <ul className="space-y-2">
                  {analysis.weaknesses?.map((w, i) => (
                    <li key={i} className="text-sm text-ink/80 flex gap-2">
                      <span className="text-red-500">−</span> {w}
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            {/* Missing keywords */}
            {analysis.missing_keywords?.length > 0 && (
              <div className="glass-card p-6">
                <h3 className="font-semibold text-ink mb-3">Missing keywords</h3>
                <div className="flex flex-wrap gap-2">
                  {analysis.missing_keywords.map((k, i) => (
                    <span key={i} className="text-xs px-3 py-1 rounded-full bg-red-50 text-red-600 border border-red-200">
                      {k}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Improved bullets */}
            <div className="glass-card p-6">
              <h3 className="font-semibold text-ink mb-3">Suggested bullet rewrites</h3>
              <ul className="space-y-3">
                {analysis.improved_bullets?.map((b, i) => (
                  <li key={i} className="text-sm text-ink/80 bg-white/40 rounded-xl p-3">
                    {b}
                  </li>
                ))}
              </ul>
            </div>

            {/* Recommendations */}
            <div className="glass-card p-6">
              <h3 className="font-semibold text-ink mb-3">Recommendations</h3>
              <ul className="space-y-2">
                {analysis.recommendations?.map((r, i) => (
                  <li key={i} className="text-sm text-ink/80 flex gap-2">
                    <span className="text-sage-dark">→</span> {r}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}