import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Sidebar from "../components/Sidebar";
import UploadResumeCard from "../components/UploadResumeCard";
import ResumeCard from "../components/ResumeCard";
import api from "../lib/api";

export default function Resumes() {
  const navigate = useNavigate();
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadResumes = async () => {
    try {
      const res = await api.get("/resume/history");
      setResumes(res.data.data || []);
    } catch (err) {
      console.error("Failed to load resumes", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadResumes();
  }, []);

 const handleUploaded = (resume) => {
    if (!resume) return;
    setResumes((prev) => [resume, ...prev]);
    navigate(`/resumes/${resume.id}`);
  };

  return (
    <div className="flex min-h-screen">
      <Sidebar />

      <main className="flex-1 p-8 max-w-[1400px]">
        <div className="mb-8">
          <h1 className="text-2xl font-semibold text-ink">Resumes</h1>
          <p className="text-muted text-sm mt-1">Upload and analyze your resumes against job descriptions</p>
        </div>

        <div className="mb-8 max-w-xl">
          <UploadResumeCard onUploaded={handleUploaded} />
        </div>

        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-ink">All resumes</h2>
          <span className="text-sm text-muted">{resumes.length} total</span>
        </div>

        {loading ? (
          <p className="text-muted text-sm">Loading...</p>
        ) : resumes.length === 0 ? (
          <div className="glass-card p-8 text-center">
            <p className="text-muted text-sm">No resumes uploaded yet — drop one above to get started</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {resumes.filter(Boolean).map((r) => (
              <div key={r.id} onClick={() => navigate(`/resumes/${r.id}`)}>
                <ResumeCard
                  filename={r.filename}
                  score={r.analysis_result?.ats_score}
                  date={new Date(r.created_at).toLocaleDateString()}
                />
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}