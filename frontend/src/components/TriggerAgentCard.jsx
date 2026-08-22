import { useState, useRef } from "react";
import { Bot, Loader2 } from "lucide-react";
import api from "../lib/api";

export default function TriggerAgentCard({ onTriggered }) {
  const [dragging, setDragging] = useState(false);
  const [triggering, setTriggering] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef(null);

  const handleFile = async (file) => {
    if (!file) return;

    const validTypes = [
      "application/pdf",
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ];
    if (!validTypes.includes(file.type)) {
      setError("Only PDF and DOCX files are supported.");
      return;
    }

    setError("");
    setTriggering(true);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await api.post("/agent/trigger", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      if (!response.data.success) {
        setError(response.data.message || "Failed to trigger the agent.");
        return;
      }

      onTriggered();
    } catch (err) {
      setError(err.response?.data?.detail || "Agent trigger failed. Please try again.");
    } finally {
      setTriggering(false);
    }
  };

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        handleFile(e.dataTransfer.files[0]);
      }}
      onClick={() => !triggering && inputRef.current?.click()}
      className={`glass-card p-8 text-center cursor-pointer transition-all duration-200 border-2 border-dashed ${
        dragging ? "border-sage bg-sage/5" : "border-white/40"
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx"
        className="hidden"
        onChange={(e) => handleFile(e.target.files[0])}
      />

      {triggering ? (
        <>
          <Loader2 className="w-8 h-8 text-sage-dark mx-auto mb-3 animate-spin" />
          <p className="text-sm font-medium text-ink">Sending resume to the job agent...</p>
          <p className="text-xs text-muted mt-1">This kicks off resume parsing and job discovery</p>
        </>
      ) : (
        <>
          <Bot className="w-8 h-8 text-sage-dark mx-auto mb-3" />
          <p className="text-sm font-medium text-ink">Drop your resume here to run the job agent</p>
          <p className="text-xs text-muted mt-1">PDF or DOCX, up to 5MB</p>
        </>
      )}

      {error && <p className="text-xs text-red-600 mt-3">{error}</p>}
    </div>
  );
}