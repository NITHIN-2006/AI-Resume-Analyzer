import { useEffect, useState } from "react";
import Sidebar from "../components/Sidebar";
import BarStat from "../components/widgets/BarStat";
import RadialStat from "../components/widgets/RadialStat";
import NumberStat from "../components/widgets/NumberStat";
import ResumeCard from "../components/ResumeCard";
import InterviewCard from "../components/InterviewCard";
import api from "../lib/api";

export default function Dashboard() {
  const [resumes, setResumes] = useState([]);
  const [interviews, setInterviews] = useState([]);
  const [todos, setTodos] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [resumeRes, interviewRes, todoRes] = await Promise.all([
          api.get("/resume/history"),
          api.get("/interview/history"),
          api.get("/todos"),
        ]);
        setResumes(resumeRes.data.data || []);
        setInterviews(interviewRes.data.data || []);
        setTodos(todoRes.data.data || []);
      } catch (err) {
        console.error("Failed to load dashboard data", err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const avgScore = resumes.length
    ? Math.round(
        resumes.reduce((sum, r) => sum + (r.analysis_result?.ats_score || 0), 0) / resumes.length
      )
    : 0;

  const pendingTodos = todos.filter((t) => t.status === "pending").length;
  const upcomingInterviews = interviews.filter((i) => i.status !== "completed").length;

  return (
    <div className="flex min-h-screen">
      <Sidebar />

      <main className="flex-1 p-8 max-w-[1400px]">
        <div className="mb-8">
          <h1 className="text-2xl font-semibold text-ink">Dashboard</h1>
          <p className="text-muted text-sm mt-1">Here's what's happening with your prep</p>
        </div>

        {/* Stat widgets */}
        <div className="flex flex-wrap gap-4 mb-8">
          <BarStat data={[2, 4, 3, 5, 3]} label="Resumes analyzed this week" />
          <RadialStat percent={avgScore} label="Average ATS score" />
          <NumberStat value={pendingTodos} label="Todos pending" />
          <NumberStat value={upcomingInterviews} label="Interviews upcoming" />
        </div>

        {/* Recent resumes */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-ink">Recent resumes</h2>
            <span className="text-sm text-muted">{resumes.length} total</span>
          </div>
          {loading ? (
            <p className="text-muted text-sm">Loading...</p>
          ) : resumes.length === 0 ? (
            <div className="glass-card p-8 text-center">
              <p className="text-muted text-sm">No resumes uploaded yet</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {resumes.filter(Boolean).slice(0, 4).map((r) => (
                <ResumeCard
                  key={r.id}
                  filename={r.filename}
                  score={r.analysis_result?.ats_score}
                  date={new Date(r.created_at).toLocaleDateString()}
                />
              ))}
            </div>
          )}
        </div>

        {/* Recent interviews */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-ink">Recent interviews</h2>
            <span className="text-sm text-muted">{interviews.length} total</span>
          </div>
          {loading ? (
            <p className="text-muted text-sm">Loading...</p>
          ) : interviews.length === 0 ? (
            <div className="glass-card p-8 text-center">
              <p className="text-muted text-sm">No mock interviews yet</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
             {interviews.filter(Boolean).slice(0, 4).map((i) => (
                <InterviewCard
                  key={i.id}
                  jobTitle={i.job_title}
                  status={i.status}
                  difficulty={i.difficulty}
                  date={new Date(i.created_at).toLocaleDateString()}
                />
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}