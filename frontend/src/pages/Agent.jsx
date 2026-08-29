import { useState, useEffect } from "react";
import Sidebar from "../components/Sidebar";
import TriggerAgentCard from "../components/TriggerAgentCard";
import JobCard from "../components/JobCard";
import api from "../lib/api";

export default function Agent() {
  const [jobs, setJobs] = useState([]);
  const [loadingJobs, setLoadingJobs] = useState(false);
  const [error, setError] = useState(null);
  const [sendingDigest, setSendingDigest] = useState(false);
  const user = JSON.parse(localStorage.getItem("user") || "{}");

  const loadJobs = async () => {
    if (!user?.id) {
      console.warn("No user.id found in localStorage — can't fetch jobs");
      return;
    }

    setLoadingJobs(true);
    setError(null);

    try {
      const res = await api.get(`/agent/jobs/${user.id}`);

      // Log the raw response so we can see exactly what the backend sent back
      console.log("Raw /agent/jobs response:", res.data);

      // Handle both possible shapes defensively:
      // { success, message, data: [...] }  OR  a plain array [...]
      const jobList = Array.isArray(res.data)
        ? res.data
        : Array.isArray(res.data?.data)
        ? res.data.data
        : [];

      console.log(`Parsed ${jobList.length} jobs`);
      setJobs(jobList);
    } catch (err) {
      console.error("Failed to load jobs", err);
      setError(err?.response?.data?.message || err.message || "Failed to load jobs");
    } finally {
      setLoadingJobs(false);
    }
  };

  // Fetch jobs as soon as the page loads, not just right after a trigger
  useEffect(() => {
    loadJobs();
  }, []);

  const sendDigestNow = async () => {
    setSendingDigest(true);
    try {
      await api.post("/agent/notify");
      alert("Digest email triggered! Check your inbox in a moment.");
      // Jobs get emailed then deleted by the workflow, so refresh the list
      setTimeout(() => loadJobs(), 5000);
    } catch (err) {
      console.error("Failed to trigger digest", err);
      alert("Failed to send digest.");
    } finally {
      setSendingDigest(false);
    }
  };

  const handleTriggered = () => {
    // Give n8n a moment to run Job Discovery, then fetch again
    setTimeout(() => loadJobs(), 8000);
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
          <div className="flex items-center gap-3">
            {jobs.length > 0 && <span className="text-sm text-muted">{jobs.length} found</span>}
            <button
              onClick={sendDigestNow}
              disabled={sendingDigest}
              className="text-xs px-3 py-1 rounded-full bg-sage/15 text-sage-dark hover:bg-sage/25 transition-colors disabled:opacity-50"
            >
              {sendingDigest ? "Sending..." : "Send digest now"}
            </button>
            <button
              onClick={loadJobs}
              className="text-xs px-3 py-1 rounded-full bg-sage/15 text-sage-dark hover:bg-sage/25 transition-colors"
            >
              Refresh
            </button>
          </div>
        </div>

        {loadingJobs ? (
          <p className="text-muted text-sm">Looking for matches...</p>
        ) : error ? (
          <div className="glass-card p-8 text-center">
            <p className="text-red-500 text-sm">Error: {error}</p>
          </div>
        ) : jobs.length === 0 ? (
          <div className="glass-card p-8 text-center">
            <p className="text-muted text-sm">
              No matches yet — upload a resume above, or click Refresh if you just did.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {jobs.map((job) => (
              <JobCard
                key={job._id}
                title={job.job_title}
                employer={job.employer_name}
                location={
                  job.job_is_remote
                    ? "Remote"
                    : [job.job_city, job.job_state].filter(Boolean).join(", ") ||
                      "Location not specified"
                }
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