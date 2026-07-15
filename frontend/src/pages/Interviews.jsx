import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus } from "lucide-react";
import Sidebar from "../components/Sidebar";
import InterviewCard from "../components/InterviewCard";
import StartInterviewModal from "../components/StartInterviewModal";
import api from "../lib/api";

export default function Interviews() {
  const navigate = useNavigate();
  const [interviews, setInterviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);

  const loadInterviews = async () => {
    try {
      const res = await api.get("/interview/history");
      setInterviews(res.data.data || []);
    } catch (err) {
      console.error("Failed to load interviews", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadInterviews();
  }, []);

  const handleStarted = (interviewId) => {
    navigate(`/interviews/${interviewId}`);
  };

  return (
    <div className="flex min-h-screen">
      <Sidebar />

      <main className="flex-1 p-8 max-w-[1400px]">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-semibold text-ink">Mock Interviews</h1>
            <p className="text-muted text-sm mt-1">Practice with AI-generated interview questions</p>
          </div>
          <button onClick={() => setShowModal(true)} className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" />
            Start interview
          </button>
        </div>

        {loading ? (
          <p className="text-muted text-sm">Loading...</p>
        ) : interviews.length === 0 ? (
          <div className="glass-card p-8 text-center">
            <p className="text-muted text-sm">No interviews yet — start one to begin practicing</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {interviews.map((i) => (
              <div key={i.id} onClick={() => navigate(`/interviews/${i.id}`)}>
                <InterviewCard
                  jobTitle={i.job_title}
                  status={i.status}
                  difficulty={i.difficulty}
                  date={new Date(i.created_at).toLocaleDateString()}
                />
              </div>
            ))}
          </div>
        )}
      </main>

      {showModal && (
        <StartInterviewModal onClose={() => setShowModal(false)} onStarted={handleStarted} />
      )}
    </div>
  );
}