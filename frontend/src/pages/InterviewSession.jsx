import { useEffect, useState, useRef } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Mic, Square, Loader2, Volume2, Send, ArrowLeft } from "lucide-react";
import Sidebar from "../components/Sidebar";
import FinalReport from "../components/FinalReport";
import { useAudioRecorder } from "../hooks/useAudioRecorder";
import api from "../lib/api";

export default function InterviewSession() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { recording, startRecording, stopRecording } = useAudioRecorder();

  const [interview, setInterview] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState("");
  const [questionNumber, setQuestionNumber] = useState(1);
  const [totalQuestions, setTotalQuestions] = useState(1);
  const [answerText, setAnswerText] = useState("");
  const [transcribing, setTranscribing] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [lastEvaluation, setLastEvaluation] = useState(null);
  const [finalReport, setFinalReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const audioRef = useRef(null);

  useEffect(() => {
    loadInterview();
  }, [id]);

  const loadInterview = async () => {
    try {
      const res = await api.get(`/interview/${id}`);
      const data = res.data.data;
      setInterview(data);
      setTotalQuestions(data.total_questions);

      if (data.status === "completed") {
        setFinalReport(data.final_report);
      } else {
        const unanswered = data.questions[data.questions.length - 1];
        setCurrentQuestion(unanswered.question);
        setQuestionNumber(data.questions.length);
      }
    } catch (err) {
      setError("Failed to load interview");
    } finally {
      setLoading(false);
    }
  };

  const handlePlayQuestion = async () => {
    setSpeaking(true);
    try {
      const res = await api.post(
        "/interview/speak",
        { text: currentQuestion },
        { responseType: "blob" }
      );
      const audioUrl = URL.createObjectURL(res.data);
      if (audioRef.current) {
        audioRef.current.src = audioUrl;
        audioRef.current.play();
      }
    } catch (err) {
      console.error("Speech synthesis failed", err);
    } finally {
      setSpeaking(false);
    }
  };

  const handleStartRecording = async () => {
    setError("");
    try {
      await startRecording();
    } catch (err) {
      setError("Microphone access denied or unavailable.");
    }
  };

  const handleStopRecording = async () => {
    const blob = await stopRecording();
    if (!blob) return;

    setTranscribing(true);
    setError("");

    const formData = new FormData();
    formData.append("file", blob, "answer.webm");

    try {
      const res = await api.post("/interview/transcribe", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setAnswerText(res.data.data.text);
    } catch (err) {
      setError("Transcription failed. You can type your answer instead.");
    } finally {
      setTranscribing(false);
    }
  };

  const handleSubmitAnswer = async () => {
    if (!answerText.trim()) {
      setError("Please provide an answer (record or type one).");
      return;
    }

    setError("");
    setSubmitting(true);

    try {
      const res = await api.post("/interview/answer", {
        interview_id: id,
        answer: answerText,
      });
      const data = res.data.data;

      setLastEvaluation(data.evaluation);

      if (data.status === "completed") {
        setFinalReport(data.final_report);
      } else {
        setCurrentQuestion(data.next_question);
        setQuestionNumber(data.question_number);
        setAnswerText("");
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to submit answer.");
    } finally {
      setSubmitting(false);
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

  return (
    <div className="flex min-h-screen">
      <Sidebar />

      <main className="flex-1 p-8 max-w-3xl">
        <button
          onClick={() => navigate("/interviews")}
          className="flex items-center gap-2 text-sm text-muted hover:text-ink mb-6 transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to interviews
        </button>

        <div className="mb-6">
          <h1 className="text-2xl font-semibold text-ink">{interview?.job_title}</h1>
          <p className="text-muted text-sm mt-1">
            {interview?.difficulty} difficulty · {interview?.years_of_experience} yrs experience
          </p>
        </div>

        {finalReport ? (
          <FinalReport report={finalReport} />
        ) : (
          <>
            {/* Progress */}
            <div className="flex items-center gap-2 mb-6">
              {Array.from({ length: totalQuestions }).map((_, i) => (
                <div
                  key={i}
                  className={`h-1.5 flex-1 rounded-full ${
                    i < questionNumber ? "bg-sage" : "bg-white/50"
                  }`}
                />
              ))}
            </div>
            <p className="text-xs text-muted mb-4">
              Question {questionNumber} of {totalQuestions}
            </p>

            {/* Previous answer's evaluation */}
            {lastEvaluation && (
              <div className="glass-card p-5 mb-6 border-l-4 border-sage">
                <p className="text-sm font-medium text-ink mb-2">Feedback on your last answer</p>
                <p className="text-sm text-ink/80 mb-3">{lastEvaluation.feedback}</p>
                <div className="flex flex-wrap gap-3 text-xs text-muted">
                  <span>Technical: {lastEvaluation.technical_score}/10</span>
                  <span>Communication: {lastEvaluation.communication_score}/10</span>
                  <span>Relevance: {lastEvaluation.relevance_score}/10</span>
                </div>
              </div>
            )}

            {/* Current question */}
            <div className="glass-card p-6 mb-6">
              <div className="flex items-start justify-between gap-4">
                <p className="text-lg text-ink font-medium leading-relaxed">{currentQuestion}</p>
                <button
                  onClick={handlePlayQuestion}
                  disabled={speaking}
                  className="shrink-0 w-9 h-9 rounded-full bg-ink/5 flex items-center justify-center hover:bg-ink/10 transition-colors"
                >
                  <Volume2 className="w-4 h-4 text-ink/70" />
                </button>
              </div>
              <audio ref={audioRef} className="hidden" />
            </div>

            {/* Answer input */}
            <div className="glass-card p-6">
              <div className="flex items-center justify-between mb-3">
                <p className="text-sm font-medium text-ink">Your answer</p>
                <button
                  onClick={recording ? handleStopRecording : handleStartRecording}
                  disabled={transcribing}
                  className={`flex items-center gap-2 text-sm font-medium px-4 py-2 rounded-xl transition-all ${
                    recording
                      ? "bg-red-500 text-white"
                      : "bg-sage/15 text-sage-dark hover:bg-sage/25"
                  }`}
                >
                  {recording ? <Square className="w-3.5 h-3.5" /> : <Mic className="w-3.5 h-3.5" />}
                  {recording ? "Stop recording" : "Record answer"}
                </button>
              </div>

              {transcribing && (
                <p className="text-xs text-muted mb-2 flex items-center gap-2">
                  <Loader2 className="w-3 h-3 animate-spin" />
                  Transcribing your answer...
                </p>
              )}

              <textarea
                value={answerText}
                onChange={(e) => setAnswerText(e.target.value)}
                placeholder="Your transcribed answer will appear here — you can also type or edit directly"
                rows={5}
                className="input-field resize-none"
              />

              {error && <p className="text-sm text-red-600 mt-3">{error}</p>}

              <button
                onClick={handleSubmitAnswer}
                disabled={submitting || transcribing}
                className="btn-primary w-full mt-4 flex items-center justify-center gap-2"
              >
                {submitting ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Evaluating your answer...
                  </>
                ) : (
                  <>
                    <Send className="w-4 h-4" />
                    Submit answer
                  </>
                )}
              </button>
            </div>
          </>
        )}
      </main>
    </div>
  );
}