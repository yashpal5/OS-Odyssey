import React from "react";
import { Link, NavLink, Outlet } from "react-router-dom";
import { useAsync } from "../lib/hooks";
import { api } from "../lib/api";

export const Layout: React.FC = () => {
  const { data: health } = useAsync(() => api.health(), []);

  return (
    <div className="shell">
      <aside className="rail">
        <Link to="/" className="brand">
          <div className="brand-mark" aria-hidden="true" />
          <span>OS Odyssey</span>
        </Link>

        <nav className="nav" aria-label="Main Navigation">
          <NavLink to="/" end className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Overview</span>
          </NavLink>
          <NavLink to="/syllabus" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Syllabus</span>
          </NavLink>

          <div style={{ padding: "8px 12px 2px", fontSize: "11px", fontWeight: 700, color: "var(--muted)", letterSpacing: "0.08em" }}>
            CORE LABS
          </div>

          <NavLink to="/labs/cpu-scheduling" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>CPU Lab</span>
          </NavLink>
          <NavLink to="/labs/memory-allocation" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Memory Lab</span>
          </NavLink>
          <NavLink to="/labs/page-replacement" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Paging Lab</span>
          </NavLink>
          <NavLink to="/labs/deadlock" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Deadlock Lab</span>
          </NavLink>
          <NavLink to="/labs/disk" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Disk Lab</span>
          </NavLink>
          <NavLink to="/labs/synchronization" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Sync Lab</span>
          </NavLink>
          <NavLink to="/labs/linux" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Linux Lab</span>
          </NavLink>

          <div style={{ padding: "8px 12px 2px", fontSize: "11px", fontWeight: 700, color: "var(--muted)", letterSpacing: "0.08em" }}>
            EXAM & BENCHMARK
          </div>

          <NavLink to="/practice" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Exam Practice</span>
          </NavLink>
          <NavLink to="/compare" className={({ isActive }) => (isActive ? "active" : "")}>
            <span className="nav-dot" />
            <span>Compare</span>
          </NavLink>
        </nav>

        <div className="rail-foot">
          <div className="row" style={{ gap: "6px" }}>
            <span className={`chip-dot ${health?.status === "ok" ? "chip-ok" : "chip-warn"}`} />
            <span>{health ? `v${health.version} · Core Engines Active` : "Connecting..."}</span>
          </div>
          <div className="muted small">
            {health?.environment.platform ? `${health.environment.platform} (Py ${health.environment.python})` : "Local engine"}
          </div>
        </div>
      </aside>

      <main className="main">
        <Outlet />
      </main>
    </div>
  );
};
