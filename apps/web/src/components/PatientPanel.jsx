import React from "react";
import { ClipboardIcon } from "./Icons";

export default function PatientPanel({ patientData }) {
  const fields = [
    { label: "Age", value: patientData.age + " years" },
    { label: "Sex", value: patientData.sex_label },
    { label: "Chest Pain", value: patientData.chest_pain_label },
    { label: "Resting BP", value: patientData.resting_bp_s + " mmHg" },
    { label: "Cholesterol", value: patientData.cholesterol === 0 ? "Not measured" : patientData.cholesterol + " mg/dl" },
    { label: "Fasting Blood Sugar", value: patientData.fasting_blood_sugar_label },
    { label: "Resting ECG", value: patientData.resting_ecg_label },
    { label: "Max Heart Rate", value: patientData.max_heart_rate + " bpm" },
    { label: "Exercise Angina", value: patientData.exercise_angina_label },
    { label: "ST Depression", value: patientData.oldpeak.toFixed(1) },
    { label: "ST Slope", value: patientData.st_slope_label },
  ];
  return (
    <div className="patient-panel">
      <div className="patient-panel-header">
        <span style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <ClipboardIcon size={15} color="#94a3b8" />
          Patient Clinical Data
        </span>
        <span className="panel-note">Reference only — visible to trainer</span>
      </div>
      <div className="patient-panel-grid">
        {fields.map((f, i) => (
          <div key={i} className="patient-panel-item">
            <div className="panel-label">{f.label}</div>
            <div className="panel-value">{f.value}</div>
          </div>
        ))}
      </div>
    </div>
  );
}