import React, { useState } from "react";
import { SearchIcon, HistoryIcon } from "../components/Icons";
import { groupSessionsByDate } from "../components/Sidebar";

const GROUP_LABELS = [
  { key: "today",     label: "Today" },
  { key: "yesterday", label: "Yesterday" },
  { key: "lastWeek",  label: "Last 7 Days" },
  { key: "older",     label: "Older" },
];

function SessionCard({ session, onClick }) {
  const date = new Date(session.created_at).toLocaleDateString("en-AU", {
    weekday: "short", day: "numeric", month: "short", year: "numeric",
  });
  const time = new Date(session.created_at).toLocaleTimeString("en-AU", {
    hour: "2-digit", minute: "2-digit",
  });
  return (
    <button className="hp-session-card" onClick={onClick}>
      <div className="hp-sc-left">
        <div className="hp-sc-name">{session.title || "Unknown Patient"}</div>
        <div className="hp-sc-date">{date} · {time}</div>
      </div>
      <div className="hp-sc-right">
        {session.diagnosis ? (
          <span className={"hp-sc-badge " + (session.diagnosis === "Heart Disease" ? "badge-disease" : "badge-normal")}>
            {session.diagnosis}
          </span>
        ) : (
          <span className="hp-sc-badge hp-sc-badge--pending">No diagnosis</span>
        )}
      </div>
    </button>
  );
}

export default function HistoryPage({ sessions, onSelectSession }) {
  const [search, setSearch] = useState("");

  const filtered = sessions.filter((s) =>
    !search.trim() || (s.title || "").toLowerCase().includes(search.toLowerCase())
  );

  const groups = groupSessionsByDate(filtered);
  const hasResults = filtered.length > 0;

  return (
    <div className="history-page">
      <div className="hp-header">
        <h1>History</h1>
        <p>Browse and search your past consultations</p>
      </div>

      <div className="hp-search-wrap">
        <SearchIcon size={16} color="#4a5568" />
        <input
          className="hp-search"
          placeholder="Search by patient name…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          autoFocus
        />
        {search && (
          <button className="hp-search-clear" onClick={() => setSearch("")}>
            ×
          </button>
        )}
      </div>

      {sessions.length === 0 ? (
        <div className="hp-empty">
          <HistoryIcon size={32} color="#1e2535" />
          <p>No consultations yet.</p>
          <p>Start a session from the welcome screen.</p>
        </div>
      ) : !hasResults ? (
        <div className="hp-empty">
          <SearchIcon size={32} color="#1e2535" />
          <p>No sessions matching <strong>"{search}"</strong></p>
        </div>
      ) : (
        <div className="hp-groups">
          {GROUP_LABELS.map(({ key, label }) =>
            groups[key].length > 0 ? (
              <div key={key} className="hp-group">
                <div className="hp-group-label">{label}</div>
                <div className="hp-group-cards">
                  {groups[key].map((s) => (
                    <SessionCard
                      key={s.id}
                      session={s}
                      onClick={() => onSelectSession(s.id)}
                    />
                  ))}
                </div>
              </div>
            ) : null
          )}
        </div>
      )}

      {hasResults && (
        <div className="hp-count">
          {filtered.length} {filtered.length === 1 ? "session" : "sessions"}
          {search ? ` matching "${search}"` : " total"}
        </div>
      )}
    </div>
  );
}
