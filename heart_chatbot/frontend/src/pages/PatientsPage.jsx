import React, { useState, useEffect } from "react";
import { useAuth } from "../utils/AuthContext";
import { PatientAvatar, PlusIcon, RefreshIcon } from "../components/Icons";

const PATIENT_METADATA = {
  sex: { 0: "Female", 1: "Male" },
  chest_pain_type: { 1: "Typical Angina", 2: "Atypical Angina", 3: "Non-anginal Pain", 4: "Asymptomatic" },
  fasting_blood_sugar: { 0: "False (< 120 mg/dl)", 1: "True (> 120 mg/dl)" },
  resting_ecg: { 0: "Normal", 1: "Abnormality in ST-T wave", 2: "Left ventricular hypertrophy" },
  exercise_angina: { 0: "No", 1: "Yes" },
  st_slope: { 0: "None", 1: "Upsloping", 2: "Flat", 3: "Downsloping" },
};

const DEFAULT_FORM = {
  name: "", age: 55, sex: 1, chest_pain_type: 1,
  resting_bp_s: 130, cholesterol: 200, fasting_blood_sugar: 0,
  resting_ecg: 0, max_heart_rate: 150, exercise_angina: 0,
  oldpeak: 1.0, st_slope: 1,
};

function buildPatientData(form) {
  const sex = parseInt(form.sex);
  const cpt = parseInt(form.chest_pain_type);
  const fbs = parseInt(form.fasting_blood_sugar);
  const ecg = parseInt(form.resting_ecg);
  const ea = parseInt(form.exercise_angina);
  const slope = parseInt(form.st_slope);
  return {
    name: form.name.trim() || "Custom Patient",
    age: parseInt(form.age),
    sex, sex_label: PATIENT_METADATA.sex[sex],
    chest_pain_type: cpt, chest_pain_label: PATIENT_METADATA.chest_pain_type[cpt],
    resting_bp_s: parseInt(form.resting_bp_s),
    cholesterol: parseInt(form.cholesterol),
    fasting_blood_sugar: fbs, fasting_blood_sugar_label: PATIENT_METADATA.fasting_blood_sugar[fbs],
    resting_ecg: ecg, resting_ecg_label: PATIENT_METADATA.resting_ecg[ecg],
    max_heart_rate: parseInt(form.max_heart_rate),
    exercise_angina: ea, exercise_angina_label: PATIENT_METADATA.exercise_angina[ea],
    oldpeak: parseFloat(form.oldpeak),
    st_slope: slope, st_slope_label: PATIENT_METADATA.st_slope[slope],
  };
}

function PatientCard({ patient, onStart, loading }) {
  const isFemale = patient.sex === 0;
  return (
    <div className="pp-card">
      <div className="pp-card-top">
        <PatientAvatar size={44} female={isFemale} />
        <div className="pp-card-info">
          <div className="pp-card-name">{patient.name}</div>
          <div className="pp-card-meta">{patient.age} yrs · {patient.sex_label}</div>
          <span className="pp-card-pain">{patient.chest_pain_label}</span>
        </div>
      </div>
      <div className="pp-card-stats">
        <div className="pp-card-stat">
          <span className="pp-stat-label">Resting BP</span>
          <span className={"pp-stat-val" + (patient.resting_bp_s >= 140 ? " pp-stat-hi" : "")}>{patient.resting_bp_s} mmHg</span>
        </div>
        <div className="pp-card-stat">
          <span className="pp-stat-label">Cholesterol</span>
          <span className={"pp-stat-val" + (patient.cholesterol > 240 ? " pp-stat-hi" : "")}>{patient.cholesterol || "—"} mg/dl</span>
        </div>
        <div className="pp-card-stat">
          <span className="pp-stat-label">Max HR</span>
          <span className="pp-stat-val">{patient.max_heart_rate} bpm</span>
        </div>
      </div>
      <button className="pp-card-btn" onClick={() => onStart(patient)} disabled={loading}>
        Start Consultation →
      </button>
    </div>
  );
}

export default function PatientsPage({ onStartSession, loading }) {
  const { authFetch } = useAuth();
  const [roster, setRoster] = useState([]);
  const [rosterLoading, setRosterLoading] = useState(false);
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState(DEFAULT_FORM);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => { loadRoster(); }, []);

  async function loadRoster() {
    setRosterLoading(true);
    try {
      const res = await authFetch("/patients/roster?n=9");
      setRoster(await res.json());
    } catch (err) { console.error(err); }
    finally { setRosterLoading(false); }
  }

  function handleChange(field, val) {
    setForm((f) => ({ ...f, [field]: val }));
  }

  async function handleCreate(e) {
    e.preventDefault();
    setSubmitting(true);
    try { await onStartSession(buildPatientData(form)); }
    finally { setSubmitting(false); }
  }

  if (showCreate) {
    return (
      <div className="pp-page">
        <div className="hp-header">
          <h1>Create Patient</h1>
          <p>Define clinical parameters for a custom consultation</p>
        </div>
        <button className="wc-back-btn" onClick={() => setShowCreate(false)}>← Back to roster</button>
        <form className="pp-create-form" onSubmit={handleCreate}>
          <div className="wc-form-row wc-form-row--full">
            <div className="wc-form-field">
              <label>Patient Name</label>
              <input value={form.name} onChange={(e) => handleChange("name", e.target.value)} placeholder="e.g. John Smith" />
            </div>
          </div>
          <div className="wc-form-row">
            <div className="wc-form-field"><label>Age</label><input type="number" min={30} max={77} value={form.age} onChange={(e) => handleChange("age", e.target.value)} /></div>
            <div className="wc-form-field"><label>Sex</label><select value={form.sex} onChange={(e) => handleChange("sex", e.target.value)}><option value={1}>Male</option><option value={0}>Female</option></select></div>
            <div className="wc-form-field"><label>Chest Pain Type</label><select value={form.chest_pain_type} onChange={(e) => handleChange("chest_pain_type", e.target.value)}><option value={1}>Typical Angina</option><option value={2}>Atypical Angina</option><option value={3}>Non-anginal Pain</option><option value={4}>Asymptomatic</option></select></div>
          </div>
          <div className="wc-form-row">
            <div className="wc-form-field"><label>Resting BP (mmHg)</label><input type="number" min={94} max={200} value={form.resting_bp_s} onChange={(e) => handleChange("resting_bp_s", e.target.value)} /></div>
            <div className="wc-form-field"><label>Cholesterol (mg/dl)</label><input type="number" min={0} max={600} value={form.cholesterol} onChange={(e) => handleChange("cholesterol", e.target.value)} /></div>
            <div className="wc-form-field"><label>Fasting Blood Sugar</label><select value={form.fasting_blood_sugar} onChange={(e) => handleChange("fasting_blood_sugar", e.target.value)}><option value={0}>Normal (&lt;120)</option><option value={1}>Elevated (&gt;120)</option></select></div>
          </div>
          <div className="wc-form-row">
            <div className="wc-form-field"><label>Resting ECG</label><select value={form.resting_ecg} onChange={(e) => handleChange("resting_ecg", e.target.value)}><option value={0}>Normal</option><option value={1}>ST-T Abnormality</option><option value={2}>LV Hypertrophy</option></select></div>
            <div className="wc-form-field"><label>Max Heart Rate</label><input type="number" min={71} max={202} value={form.max_heart_rate} onChange={(e) => handleChange("max_heart_rate", e.target.value)} /></div>
            <div className="wc-form-field"><label>Exercise Angina</label><select value={form.exercise_angina} onChange={(e) => handleChange("exercise_angina", e.target.value)}><option value={0}>No</option><option value={1}>Yes</option></select></div>
          </div>
          <div className="wc-form-row">
            <div className="wc-form-field"><label>ST Depression</label><input type="number" min={0} max={6.2} step={0.1} value={form.oldpeak} onChange={(e) => handleChange("oldpeak", e.target.value)} /></div>
            <div className="wc-form-field"><label>ST Slope</label><select value={form.st_slope} onChange={(e) => handleChange("st_slope", e.target.value)}><option value={0}>None</option><option value={1}>Upsloping</option><option value={2}>Flat</option><option value={3}>Downsloping</option></select></div>
            <div className="wc-form-field wc-form-field--empty" />
          </div>
          <button type="submit" className="wc-submit-btn" disabled={submitting || loading}>
            {submitting || loading ? "Starting consultation…" : "Start Consultation →"}
          </button>
        </form>
      </div>
    );
  }

  return (
    <div className="pp-page">
      <div className="pp-page-header">
        <div>
          <h1>Patients</h1>
          <p>Select a patient from the roster or create a custom profile</p>
        </div>
        <div className="pp-header-actions">
          <button className="pp-refresh-btn" onClick={loadRoster} disabled={rosterLoading} title="Refresh roster">
            <RefreshIcon size={15} color="#6b7280" />
            {rosterLoading ? "Refreshing…" : "Refresh"}
          </button>
          <button className="pp-create-btn" onClick={() => setShowCreate(true)}>
            <PlusIcon size={14} color="#fff" />
            Create Patient
          </button>
        </div>
      </div>

      {rosterLoading ? (
        <div className="pp-loading">Generating patient roster…</div>
      ) : (
        <div className="pp-grid">
          {roster.map((p, i) => (
            <PatientCard key={i} patient={p} onStart={onStartSession} loading={loading} />
          ))}
        </div>
      )}
    </div>
  );
}
