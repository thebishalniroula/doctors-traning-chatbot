import React from "react";
import { HeartIcon, PlusIcon, LogoutIcon, PatientAvatar, DoctorAvatar } from "./Icons";

export default function Sidebar({ sessions, activeSession, onSelectSession, onNewSession, loading, doctor, onLogout }) {
  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <div className="logo">
          <HeartIcon size={26} color="#f43f5e" />
          <span className="logo-text">CardioTrain</span>
        </div>
        <button className="btn-new-session" onClick={onNewSession} disabled={loading}>
          <PlusIcon size={14} color="#60a5fa" />
          {loading ? "Wait…" : "New Patient"}
        </button>
      </div>

      <div className="sidebar-doctor-card">
        <DoctorAvatar size={38} />
        <div className="doctor-info">
          <div className="doctor-name">{doctor.name}</div>
          <div className="doctor-email">{doctor.email}</div>
        </div>
        <button className="btn-logout" onClick={onLogout} title="Sign out">
          <LogoutIcon size={17} color="#64748b" />
        </button>
      </div>

      <div className="sidebar-section-label">
        Consultations <span className="sessions-count">{sessions.length}</span>
      </div>

      <div className="sessions-list">
        {sessions.length === 0 && (
          <div className="no-sessions">No consultations yet. Start one above.</div>
        )}
        {sessions.map((s) => (
          <div
            key={s.id}
            className={"session-item " + (activeSession === s.id ? "active" : "")}
            onClick={() => onSelectSession(s.id)}
          >
            <PatientAvatar size={30} />
            <div className="session-item-info">
              <div className="session-item-title">{s.title}</div>
              <div className="session-item-meta">
                {new Date(s.created_at).toLocaleDateString("en-AU", { day: "numeric", month: "short", year: "numeric" })}
              </div>
              {s.diagnosis && (
                <div className={"session-badge " + (s.diagnosis === "Heart Disease" ? "badge-disease" : "badge-normal")}>
                  {s.diagnosis}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      <div className="sidebar-footer">Powered by Random Forest · Kaggle Heart Dataset</div>
    </div>
  );
}