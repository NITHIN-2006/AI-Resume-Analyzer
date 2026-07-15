import { useEffect, useState } from "react";
import { Plus, Calendar, Target, Sparkles, Trash2, Check } from "lucide-react";
import Sidebar from "../components/Sidebar";
import AddEventModal from "../components/AddEventModal";
import api from "../lib/api";

const typeIcons = {
  interview: Sparkles,
  goal: Target,
  custom: Calendar,
};

const typeColors = {
  interview: "bg-sage/15 text-sage-dark",
  goal: "bg-amber-100 text-amber-700",
  custom: "bg-ink/5 text-ink/70",
};

export default function Planner() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [filter, setFilter] = useState("all");

  const loadEvents = async () => {
    try {
      const res = await api.get("/planner/events");
      setEvents(res.data.data || []);
    } catch (err) {
      console.error("Failed to load events", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEvents();
  }, []);

  const handleCreated = (event) => {
    setEvents((prev) => [...prev, event].sort((a, b) => new Date(a.event_date) - new Date(b.event_date)));
    setShowModal(false);
  };

  const handleToggleComplete = async (event) => {
    try {
      const res = await api.put(`/planner/events/${event.id}`, { completed: !event.completed });
      setEvents((prev) => prev.map((e) => (e.id === event.id ? res.data.data : e)));
    } catch (err) {
      console.error("Failed to update event", err);
    }
  };

  const handleDelete = async (eventId) => {
    try {
      await api.delete(`/planner/events/${eventId}`);
      setEvents((prev) => prev.filter((e) => e.id !== eventId));
    } catch (err) {
      console.error("Failed to delete event", err);
    }
  };

  const filteredEvents = filter === "all" ? events : events.filter((e) => e.event_type === filter);
  const upcoming = filteredEvents.filter((e) => !e.completed);
  const past = filteredEvents.filter((e) => e.completed);

  return (
    <div className="flex min-h-screen">
      <Sidebar />

      <main className="flex-1 p-8 max-w-4xl">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-semibold text-ink">Planner</h1>
            <p className="text-muted text-sm mt-1">Interview dates and goals in one place</p>
          </div>
          <button onClick={() => setShowModal(true)} className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" />
            Add event
          </button>
        </div>

        {/* Filter pills */}
        <div className="flex gap-2 mb-6">
          {["all", "interview", "goal", "custom"].map((t) => (
            <button
              key={t}
              onClick={() => setFilter(t)}
              className={`text-sm font-medium px-4 py-1.5 rounded-full transition-all capitalize ${
                filter === t ? "bg-ink text-cream" : "bg-white/50 text-muted hover:bg-white/80"
              }`}
            >
              {t}
            </button>
          ))}
        </div>

        {loading ? (
          <p className="text-muted text-sm">Loading...</p>
        ) : (
          <div className="space-y-8">
            {/* Upcoming */}
            <div>
              <h2 className="text-sm font-semibold text-muted uppercase tracking-wide mb-3">Upcoming</h2>
              {upcoming.length === 0 ? (
                <div className="glass-card p-6 text-center">
                  <p className="text-muted text-sm">Nothing on the calendar yet</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {upcoming.map((event) => {
                    const Icon = typeIcons[event.event_type] || Calendar;
                    return (
                      <div key={event.id} className="glass-card p-4 flex items-center gap-4">
                        <div className={`w-10 h-10 rounded-xl flex items-center justify-center shrink-0 ${typeColors[event.event_type]}`}>
                          <Icon className="w-4 h-4" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="font-medium text-ink text-sm truncate">{event.title}</p>
                          {event.description && (
                            <p className="text-xs text-muted truncate mt-0.5">{event.description}</p>
                          )}
                        </div>
                        <p className="text-xs text-muted shrink-0">
                          {new Date(event.event_date).toLocaleDateString(undefined, {
                            month: "short", day: "numeric", year: "numeric",
                          })}
                        </p>
                        <button
                          onClick={() => handleToggleComplete(event)}
                          className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-sage/15 text-muted hover:text-sage-dark transition-colors shrink-0"
                          title="Mark done"
                        >
                          <Check className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleDelete(event.id)}
                          className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-red-50 text-muted hover:text-red-500 transition-colors shrink-0"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Completed */}
            {past.length > 0 && (
              <div>
                <h2 className="text-sm font-semibold text-muted uppercase tracking-wide mb-3">Completed</h2>
                <div className="space-y-3">
                  {past.map((event) => {
                    const Icon = typeIcons[event.event_type] || Calendar;
                    return (
                      <div key={event.id} className="glass-card p-4 flex items-center gap-4 opacity-60">
                        <div className={`w-10 h-10 rounded-xl flex items-center justify-center shrink-0 ${typeColors[event.event_type]}`}>
                          <Icon className="w-4 h-4" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="font-medium text-ink text-sm truncate line-through">{event.title}</p>
                        </div>
                        <p className="text-xs text-muted shrink-0">
                          {new Date(event.event_date).toLocaleDateString()}
                        </p>
                        <button
                          onClick={() => handleDelete(event.id)}
                          className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-red-50 text-muted hover:text-red-500 transition-colors shrink-0"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </div>
        )}
      </main>

      {showModal && <AddEventModal onClose={() => setShowModal(false)} onCreated={handleCreated} />}
    </div>
  );
}