import { useNavigate, useLocation } from "react-router-dom";
import {
  LayoutDashboard, FileText, MessageSquare, Calendar, CheckSquare, Settings, LogOut, Bot,
} from "lucide-react";

const navItems = [
  { icon: LayoutDashboard, label: "Dashboard", path: "/dashboard" },
  { icon: FileText, label: "Resumes", path: "/resumes" },
  { icon: MessageSquare, label: "Interviews", path: "/interviews" },
  { icon: Bot, label: "Job Agent", path: "/agent" },
  { icon: Calendar, label: "Planner", path: "/planner" },
  { icon: CheckSquare, label: "Todos", path: "/todos" },
  { icon: Settings, label: "Settings", path: "/settings" },
];

export default function Sidebar() {
  const navigate = useNavigate();
  const location = useLocation();
  const user = JSON.parse(localStorage.getItem("user") || "{}");

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user");
    navigate("/login");
  };

  return (
    <aside className="w-64 bg-ink text-cream/90 flex flex-col h-screen sticky top-0 px-4 py-6">
      <div className="px-3 mb-8">
        <h1 className="text-lg font-semibold text-cream">ResumeAI</h1>
        <p className="text-xs text-cream/50 mt-0.5">Analyzer & Interview Coach</p>
      </div>

      <nav className="flex-1 space-y-1">
        {navItems.map(({ icon: Icon, label, path }) => {
          const active = location.pathname === path;
          return (
            <button
              key={path}
              onClick={() => navigate(path)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 ${
                active
                  ? "bg-cream/10 text-cream"
                  : "text-cream/60 hover:bg-cream/5 hover:text-cream/90"
              }`}
            >
              <Icon className="w-4 h-4" />
              {label}
            </button>
          );
        })}
      </nav>

      <div className="border-t border-cream/10 pt-4 mt-4">
        <div className="flex items-center gap-3 px-3 mb-3">
          <div className="w-8 h-8 rounded-full bg-sage flex items-center justify-center text-xs font-semibold text-ink shrink-0">
            {(user.name || "U").charAt(0).toUpperCase()}
          </div>
          <div className="min-w-0">
            <p className="text-sm font-medium text-cream truncate">{user.name || "User"}</p>
            <p className="text-xs text-cream/50 truncate">{user.email || ""}</p>
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-cream/60 hover:bg-cream/5 hover:text-cream/90 transition-all duration-150"
        >
          <LogOut className="w-4 h-4" />
          Log out
        </button>
      </div>
    </aside>
  );
}