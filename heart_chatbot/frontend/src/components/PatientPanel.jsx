import React from "react";
import { PatientAvatar } from "./Icons";

function DataRow({ label, value, highlight }) {
  return (
    <div className={"rs-data-row" + (highlight ? " highlight" : "")}>
      <span className="rs-data-label">{label}</span>
      <span className="rs-data-value">{value}</span>
    </div>
  );
}

export default function PatientPanel({ patientData }) {
  if (!patientData) return null;

  const p = patientData;
  const isFemale = p.sex === 0;

  const isHighRiskBP = p.resting_bp_s >= 140;
  const isHighChol = p.cholesterol > 240;
  const hasAngina = p.exercise_angina_label === "Yes";
  const hasHighFBS = p.fasting_blood_sugar === 1;

  return (
    <aside className="right-sidebar">
      <div className="rs-header">
        <span className="rs-header-label">Patient Details</span>
        <span className="rs-ref-note">Reference only</span>
      </div>

      <div className="rs-patient-identity">
        <PatientAvatar size={48} female={isFemale} />
        <div className="rs-identity-info">
          <div className="rs-patient-name">{p.name || "Unknown Patient"}</div>
          <div className="rs-patient-meta">
            {p.age} yrs · {p.sex_label}
          </div>
          <div className="rs-chest-pain-badge">{p.chest_pain_label}</div>
        </div>
      </div>

      <div className="rs-divider" />

      <div className="rs-section-label">Clinical Data</div>

      <div className="rs-data-list">
        <DataRow
          label="Resting BP"
          value={`${p.resting_bp_s} mmHg`}
          highlight={isHighRiskBP}
        />
        <DataRow
          label="Cholesterol"
          value={
            p.cholesterol === 0
              ? "Not measured"
              : `${p.cholesterol} mg/dl`
          }
          highlight={isHighChol}
        />
        <DataRow
          label="Fasting Blood Sugar"
          value={p.fasting_blood_sugar_label}
          highlight={hasHighFBS}
        />
        <DataRow label="Resting ECG" value={p.resting_ecg_label} />
        <DataRow
          label="Max Heart Rate"
          value={`${p.max_heart_rate} bpm`}
        />
        <DataRow
          label="Exercise Angina"
          value={p.exercise_angina_label}
          highlight={hasAngina}
        />
        <DataRow
          label="ST Depression"
          value={p.oldpeak.toFixed(1)}
          highlight={p.oldpeak >= 2.0}
        />
        <DataRow label="ST Slope" value={p.st_slope_label} />
      </div>

      <div className="rs-footer">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="#374151" strokeWidth="2" />
          <line x1="12" y1="8" x2="12" y2="12" stroke="#374151" strokeWidth="2" strokeLinecap="round" />
          <circle cx="12" cy="16" r="1" fill="#374151" />
        </svg>
        Highlighted rows indicate elevated values
      </div>
    </aside>
  );
}
