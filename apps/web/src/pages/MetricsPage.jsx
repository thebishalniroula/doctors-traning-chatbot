import React, { useState, useEffect } from "react";
import { useAuth } from "../utils/AuthContext";

function StatCard({ label, value, sub, accent }) {
  return (
    <div className={"mtr-stat-card" + (accent ? " mtr-stat-card--" + accent : "")}>
      <div className="mtr-stat-label">{label}</div>
      <div className="mtr-stat-value">{value}</div>
      {sub && <div className="mtr-stat-sub">{sub}</div>}
    </div>
  );
}

function AccuracyBar({ label, correct, total, accuracy, color }) {
  return (
    <div className="mtr-acc-row">
      <div className="mtr-acc-label">{label}</div>
      <div className="mtr-acc-bar-wrap">
        <div
          className={"mtr-acc-bar-fill mtr-acc-bar--" + color}
          style={{ width: total > 0 ? accuracy + "%" : "0%" }}
        />
      </div>
      <div className="mtr-acc-pct">{total > 0 ? accuracy + "%" : "—"}</div>
      <div className="mtr-acc-count">{total > 0 ? `${correct}/${total}` : "No data"}</div>
    </div>
  );
}

function RecentTable({ rows }) {
  if (!rows || rows.length === 0) {
    return (
      <div className="mtr-empty">
        No diagnosed sessions yet. Make a diagnosis during a consultation to see your history here.
      </div>
    );
  }
  return (
    <table className="mtr-recent-table">
      <thead>
        <tr>
          <th>Patient</th>
          <th>Actual</th>
          <th>Your Diagnosis</th>
          <th>Result</th>
          <th>Date</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r, i) => (
          <tr key={i}>
            <td className="mtr-td-name">{r.patient_name}</td>
            <td>
              <span className={"mtr-condition-badge mtr-condition-badge--" + (r.actual === "Heart Disease" ? "disease" : "normal")}>
                {r.actual === "Heart Disease" ? "Heart Disease" : "Normal"}
              </span>
            </td>
            <td>
              <span className={"mtr-condition-badge mtr-condition-badge--" + (r.doctor_diagnosis === "Heart Disease" ? "disease" : "normal")}>
                {r.doctor_diagnosis}
              </span>
            </td>
            <td>
              <span className={"mtr-result " + (r.correct ? "mtr-result--correct" : "mtr-result--wrong")}>
                {r.correct ? "✓ Correct" : "✗ Wrong"}
              </span>
            </td>
            <td className="mtr-td-date">
              {new Date(r.date).toLocaleDateString("en-AU", { day: "numeric", month: "short", year: "numeric" })}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default function MetricsPage() {
  const { authFetch } = useAuth();
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    authFetch("/metrics")
      .then((r) => r.json())
      .then((d) => { setMetrics(d); setLoading(false); })
      .catch(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="metrics-page metrics-page--loading">
        <div className="mtr-loading-text">Loading metrics…</div>
      </div>
    );
  }

  if (!metrics) {
    return (
      <div className="metrics-page metrics-page--loading">
        <div className="mtr-loading-text">Failed to load metrics.</div>
      </div>
    );
  }

  const { total_sessions, diagnosed_count, revealed_count, correct_count, incorrect_count,
    accuracy, streak, avg_messages, disease_breakdown, false_positive, false_negative, recent } = metrics;

  const accuracyAccent = accuracy >= 75 ? "good" : accuracy >= 50 ? "medium" : "bad";

  return (
    <div className="metrics-page">
      <div className="mtr-header">
        <h1>Performance Overview</h1>
        <p>Track your diagnostic accuracy and learning progress</p>
      </div>

      <div className="mtr-stats-grid">
        <StatCard label="Total Consultations" value={total_sessions} sub={`${revealed_count} revealed without diagnosing`} />
        <StatCard label="Self-Diagnosed" value={diagnosed_count} sub={`${correct_count} correct · ${incorrect_count} wrong`} />
        <StatCard
          label="Accuracy"
          value={diagnosed_count > 0 ? accuracy + "%" : "—"}
          sub={diagnosed_count > 0 ? `across ${diagnosed_count} attempts` : "No diagnosis attempts yet"}
          accent={diagnosed_count > 0 ? accuracyAccent : undefined}
        />
        <StatCard
          label="Current Streak"
          value={streak}
          sub={streak === 1 ? "consecutive correct" : streak === 0 ? "start diagnosing!" : "consecutive correct"}
          accent={streak >= 5 ? "good" : undefined}
        />
      </div>

      <div className="mtr-grid-two">
        <div className="mtr-section">
          <div className="mtr-section-title">Accuracy by Condition</div>
          <AccuracyBar
            label="Heart Disease"
            correct={disease_breakdown["Heart Disease"].correct}
            total={disease_breakdown["Heart Disease"].total}
            accuracy={disease_breakdown["Heart Disease"].accuracy}
            color="disease"
          />
          <AccuracyBar
            label="Normal"
            correct={disease_breakdown["Normal"].correct}
            total={disease_breakdown["Normal"].total}
            accuracy={disease_breakdown["Normal"].accuracy}
            color="normal"
          />
          {diagnosed_count === 0 && (
            <div className="mtr-no-data">Make diagnosis attempts during consultations to see condition-specific accuracy.</div>
          )}
        </div>

        <div className="mtr-section">
          <div className="mtr-section-title">Diagnostic Errors</div>
          <div className="mtr-error-grid">
            <div className="mtr-error-card mtr-error-card--fp">
              <div className="mtr-error-count">{false_positive}</div>
              <div className="mtr-error-label">False Positives</div>
              <div className="mtr-error-desc">Said "Heart Disease" — was actually Normal</div>
            </div>
            <div className="mtr-error-card mtr-error-card--fn">
              <div className="mtr-error-count">{false_negative}</div>
              <div className="mtr-error-label">False Negatives</div>
              <div className="mtr-error-desc">Said "Normal" — missed Heart Disease</div>
            </div>
          </div>
          <div className="mtr-error-note">
            {false_negative > false_positive
              ? "You tend to under-diagnose — consider asking more about exercise tolerance and ST changes."
              : false_positive > false_negative
              ? "You tend to over-diagnose — look more carefully at protective factors."
              : false_positive === 0 && false_negative === 0 && diagnosed_count === 0
              ? "No errors tracked yet."
              : "Your false positive and false negative rates are balanced."}
          </div>
        </div>
      </div>

      <div className="mtr-section">
        <div className="mtr-section-title">Recent Diagnosed Sessions</div>
        <RecentTable rows={recent} />
      </div>

      {avg_messages > 0 && (
        <div className="mtr-footer-note">
          Average of <strong>{avg_messages}</strong> messages per consultation
        </div>
      )}
    </div>
  );
}
