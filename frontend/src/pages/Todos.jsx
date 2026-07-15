import { useEffect, useState } from "react";
import { Plus, Trash2, Circle, CheckCircle2 } from "lucide-react";
import Sidebar from "../components/Sidebar";
import api from "../lib/api";

const priorityColors = {
  high: "bg-red-50 text-red-600",
  medium: "bg-amber-100 text-amber-700",
  low: "bg-sage/15 text-sage-dark",
};

export default function Todos() {
  const [todos, setTodos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [newTitle, setNewTitle] = useState("");
  const [newPriority, setNewPriority] = useState("medium");
  const [adding, setAdding] = useState(false);
  const [filter, setFilter] = useState("all");

  const loadTodos = async () => {
    try {
      const res = await api.get("/todos");
      setTodos(res.data.data || []);
    } catch (err) {
      console.error("Failed to load todos", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTodos();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    if (!newTitle.trim()) return;

    setAdding(true);
    try {
      const res = await api.post("/todos", { title: newTitle, priority: newPriority });
      setTodos((prev) => [res.data.data, ...prev]);
      setNewTitle("");
      setNewPriority("medium");
    } catch (err) {
      console.error("Failed to add todo", err);
    } finally {
      setAdding(false);
    }
  };

  const handleToggle = async (todo) => {
    const newStatus = todo.status === "done" ? "pending" : "done";
    try {
      const res = await api.put(`/todos/${todo.id}`, { status: newStatus });
      setTodos((prev) => prev.map((t) => (t.id === todo.id ? res.data.data : t)));
    } catch (err) {
      console.error("Failed to update todo", err);
    }
  };

  const handleDelete = async (todoId) => {
    try {
      await api.delete(`/todos/${todoId}`);
      setTodos((prev) => prev.filter((t) => t.id !== todoId));
    } catch (err) {
      console.error("Failed to delete todo", err);
    }
  };

  const filteredTodos = todos.filter((t) => {
    if (filter === "all") return true;
    return t.status === filter;
  });

  const pendingCount = todos.filter((t) => t.status === "pending").length;

  return (
    <div className="flex min-h-screen">
      <Sidebar />

      <main className="flex-1 p-8 max-w-3xl">
        <div className="mb-8">
          <h1 className="text-2xl font-semibold text-ink">Todos</h1>
          <p className="text-muted text-sm mt-1">{pendingCount} pending</p>
        </div>

        {/* Quick-add */}
        <form onSubmit={handleAdd} className="glass-card p-4 mb-6 flex items-center gap-3">
          <input
            type="text"
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
            placeholder="Add a new todo..."
            className="flex-1 bg-transparent border-none outline-none text-sm text-ink placeholder:text-muted"
          />
          <select
            value={newPriority}
            onChange={(e) => setNewPriority(e.target.value)}
            className="text-xs bg-white/60 border border-white/80 rounded-lg px-2 py-1.5 text-ink"
          >
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>
          <button
            type="submit"
            disabled={adding || !newTitle.trim()}
            className="w-9 h-9 rounded-xl bg-ink text-cream flex items-center justify-center hover:bg-sage-dark transition-colors disabled:opacity-40 shrink-0"
          >
            <Plus className="w-4 h-4" />
          </button>
        </form>

        {/* Filter pills */}
        <div className="flex gap-2 mb-6">
          {["all", "pending", "done"].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`text-sm font-medium px-4 py-1.5 rounded-full transition-all capitalize ${
                filter === f ? "bg-ink text-cream" : "bg-white/50 text-muted hover:bg-white/80"
              }`}
            >
              {f}
            </button>
          ))}
        </div>

        {loading ? (
          <p className="text-muted text-sm">Loading...</p>
        ) : filteredTodos.length === 0 ? (
          <div className="glass-card p-8 text-center">
            <p className="text-muted text-sm">No todos here</p>
          </div>
        ) : (
          <div className="space-y-2">
            {filteredTodos.map((todo) => (
              <div key={todo.id} className="glass-card p-4 flex items-center gap-3">
                <button
                  onClick={() => handleToggle(todo)}
                  className="text-muted hover:text-sage-dark transition-colors shrink-0"
                >
                  {todo.status === "done" ? (
                    <CheckCircle2 className="w-5 h-5 text-sage-dark" />
                  ) : (
                    <Circle className="w-5 h-5" />
                  )}
                </button>

                <div className="flex-1 min-w-0">
                  <p className={`text-sm text-ink ${todo.status === "done" ? "line-through text-muted" : ""}`}>
                    {todo.title}
                  </p>
                  {todo.description && (
                    <p className="text-xs text-muted mt-0.5 truncate">{todo.description}</p>
                  )}
                </div>

                <span className={`text-xs font-medium px-2.5 py-1 rounded-full shrink-0 ${priorityColors[todo.priority]}`}>
                  {todo.priority}
                </span>

                {todo.due_date && (
                  <span className="text-xs text-muted shrink-0">
                    {new Date(todo.due_date).toLocaleDateString()}
                  </span>
                )}

                <button
                  onClick={() => handleDelete(todo.id)}
                  className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-red-50 text-muted hover:text-red-500 transition-colors shrink-0"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}