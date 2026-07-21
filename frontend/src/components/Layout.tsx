import type { ReactNode } from "react";
import { NavLink } from "react-router-dom";
import { Eraser, History, LayoutDashboard, Moon, Sun } from "lucide-react";

interface Props {
  theme: "dark" | "light";
  onToggleTheme: () => void;
  children: ReactNode;
}

export function Layout({ theme, onToggleTheme, children }: Props) {
  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">
            <Eraser size={20} strokeWidth={2.4} />
          </div>
          <div>
            <h1>RemoveBG BiRefNet</h1>
            <p>Xóa nền ảnh · thống kê từng lần gen</p>
          </div>
        </div>
        <div style={{ display: "flex", gap: "0.5rem", alignItems: "center" }}>
          <nav className="nav">
            <NavLink to="/" end>
              Studio
            </NavLink>
            <NavLink to="/history">
              <History size={15} /> History
            </NavLink>
            <NavLink to="/dashboard">
              <LayoutDashboard size={15} /> Dashboard
            </NavLink>
          </nav>
          <button className="icon-btn" onClick={onToggleTheme} aria-label="Toggle theme">
            {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
          </button>
        </div>
      </header>
      {children}
    </div>
  );
}
