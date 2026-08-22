import { useState } from "react";
import Sidebar from "../components/Sidebar";
import TriggerAgentCard from "../components/TriggerAgentCard";
import JobCard from "../components/JobCard";
import api from "../lib/api";

export default function Agent() {
  const [jobs, setJobs] = useState([]);
  const [loadingJobs, setLoadingJobs] = useState(false);
  const [triggered, setTriggered] = useState(false);
  const user = JSON.parse(localStorage.getItem("user") || "{}");

  const handleTriggered = () => {
    setTriggered(true);
    // Job discovery runs asynchronously in n8n, so give it a moment before checking
    setTimeout(() => loadJobs(), 8000);
  };

  const loadJobs = async () => {
    setLoadingJobs(true);
    try {
      const res = await api.get(`/agent/jobs/${user.id}`);
      setJobs(res.data || []);
    } catch (err) {
      console.error("Failed to load jobs", err);
    } finally {
      setLoadingJobs(false);
    }
  };

  return (
    <div className="flex min-h-screen">
      <Sidebar />

      <main className="flex-1 p-8 max-w-[1400px]">
        <div className="mb-8">
          <h1 className="text-2xl font-semibold text-ink">Job Agent</h1>
          <p className="text-muted text-sm mt-1">
            Upload your resume to run automated job discovery across Indeed, LinkedIn, and Glassdoor
          </p>
        </div>

        <div className="mb-8 max-w-xl">
          <TriggerAgentCard onTriggered={handleTriggered} />
        </div>

        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-ink">Matched jobs</h2>
          {jobs.length > 0 && <span className="text-sm text-muted">{jobs.length} found</span>}
        </div>

        {!triggered ? (
          <div className="glass-card p-8 text-center">
            <p className="text-muted text-sm">Upload a resume above to see matched jobs here</p>
          </div>
        ) : loadingJobs ? (
          <p className="text-muted text-sm">Looking for matches...</p>
        ) : jobs.length === 0 ? (
          <div className="glass-card p-8 text-center">
            <p className="text-muted text-sm">No matches yet — this can take a minute. Try refreshing.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {jobs.map((job) => (
              <JobCard
                key={job._id}
                title={job.job_title}
                employer={job.employer_name}
                location={job.job_is_remote ? "Remote" : [job.job_city, job.job_state].filter(Boolean).join(", ") || "Location not specified"}
                applyLink={job.job_apply_link}
                publisher={job.job_publisher}
              />
            ))}
          </div>
        )}
      </main>
    </div>
  );
}