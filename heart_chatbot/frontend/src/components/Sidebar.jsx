import React, { useState } from "react";
import {
  HeartIcon, PlusIcon, LogoutIcon, DoctorAvatar,
  HistoryIcon, UsersIcon, MetricsIcon, ChevronDownIcon, SettingsIcon,
} from "./Icons";

function groupSessionsByDate(sessions) {
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const yesterday = new Date(today); yesterday.setDate(yesterday.getDate() - 1);
  const lastWeek = new Date(today); lastWeek.setDate(lastWeek.getDate() - 7);
  const groups = { today: [], yesterday: [], lastWeek: [], older: [] };
  sessions.forEach((s) => {
    const d = new Date(s.created_at);
    const day = new Date(d.getFullYear(), d.getMonth(), d.getDate());
    if (day >= today) groups.today.push(s);
    else if (day >= yesterday) groups.yesterday.push(s);
    else if (day >= lastWeek) groups.lastWeek.push(s);
    else groups.older.push(s);
  });
  return groups;
}

export { groupSessionsByDate };

export default function Sidebar({
  sessions,
  activeSession,
  onSelectSession,
  onNewSession,
  loading,
  doctor,
  onLogout,
  activeView,
  onSetView,
}) {
  const [recentOpen, setRecentOpen] = useState(true);

  const recent5 = sessions.slice(0, 5);

  function handleSessionClick(id) {
    onSelectSession(id);
  }

  return (
    <aside className="left-sidebar">
      <div className="ls-header">
        <div className="ls-logo">
          <HeartIcon size={18} color="#f43f5e" />
          <span className="ls-logo-text">CardioTrain AI</span>
        </div>
        <button
          className="ls-new-btn"
          onClick={() => { onSetView(null); onNewSession(); }}
          disabled={loading}
          title="New random patient"
        >
          <PlusIcon size={14} color="#6b7280" />
        </button>
      </div>

      <nav className="ls-nav">
        <button
          className={"ls-nav-item" + (activeView === "patients" ? " active" : "")}
          onClick={() => onSetView("patients")}
        >
          <UsersIcon size={15} color="currentColor" />
          <span>Patients</span>
        </button>
        <button
          className={"ls-nav-item" + (activeView === "history" ? " active" : "")}
          onClick={() => onSetView("history")}
        >
          <HistoryIcon size={15} color="currentColor" />
          <span>History</span>
        </button>
        <button
          className={"ls-nav-item" + (activeView === "metrics" ? " active" : "")}
          onClick={() => onSetView("metrics")}
        >
          <MetricsIcon size={15} color="currentColor" />
          <span>Metrics</span>
        </button>
        <button
          className={"ls-nav-item" + (activeView === "settings" ? " active" : "")}
          onClick={() => onSetView("settings")}
        >
          <SettingsIcon size={15} color="currentColor" />
          <span>Settings</span>
        </button>
      </nav>

      <div className="ls-divider" />

      <div className="ls-recent">
        <button
          className="ls-recent-header"
          onClick={() => setRecentOpen((o) => !o)}
        >
          <span>Recent Sessions</span>
          <span className={"ls-chevron" + (recentOpen ? " open" : "")}>
            <ChevronDownIcon size={13} color="currentColor" />
          </span>
        </button>

        {recentOpen && (
          <div className="ls-recent-list">
            {sessions.length === 0 ? (
              <div className="ls-recent-empty">No sessions yet.</div>
            ) : (
              <>
                {recent5.map((s) => (
                  <button
                    key={s.id}
                    className={"ls-recent-item" + (activeSession === s.id && !activeView ? " active" : "")}
                    onClick={() => handleSessionClick(s.id)}
                  >
                    <div className="ls-ri-title">{s.title || "Patient"}</div>
                    <div className="ls-ri-meta">
                      <span>{new Date(s.created_at).toLocaleDateString("en-AU", { day: "numeric", month: "short" })}</span>
                      {s.diagnosis && (
                        <span className={"ls-ri-badge " + (s.diagnosis === "Heart Disease" ? "badge-disease" : "badge-normal")}>
                          {s.diagnosis === "Heart Disease" ? "HD" : "OK"}
                        </span>
                      )}
                    </div>
                  </button>
                ))}
                {sessions.length > 5 && (
                  <button className="ls-see-more" onClick={() => onSetView("history")}>
                    See all {sessions.length} sessions →
                  </button>
                )}
              </>
            )}
          </div>
        )}
      </div>

      <div className="ls-footer">
        <DoctorAvatar size={28} />
        <div className="ls-doctor">
          <div className="ls-doctor-name">{doctor.name}</div>
          <div className="ls-doctor-email">{doctor.email}</div>
        </div>
        <button className="ls-logout" onClick={onLogout} title="Sign out">
          <LogoutIcon size={15} color="#4a5568" />
        </button>
      </div>
    </aside>
  );
}
