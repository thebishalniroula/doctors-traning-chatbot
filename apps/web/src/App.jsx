import React, { useState, useEffect } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./utils/AuthContext";
import { ThemeProvider } from "./utils/ThemeContext";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";
import PatientPanel from "./components/PatientPanel";
import MetricsPage from "./pages/MetricsPage";
import HistoryPage from "./pages/HistoryPage";
import PatientsPage from "./pages/PatientsPage";
import SettingsPage from "./pages/SettingsPage";
import { HeartIcon, PlusIcon, UsersIcon } from "./components/Icons";
import "./App.css";

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </ThemeProvider>
  );
}

function AppRoutes() {
  const { loading } = useAuth();
  if (loading) {
    return (
      <div className="splash">
        <HeartIcon size={52} color="#f43f5e" />
        <div className="splash-text">CardioTrain AI</div>
      </div>
    );
  }
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route
        path="/login"
        element={
          <PublicRoute>
            <LoginPage />
          </PublicRoute>
        }
      />
      <Route
        path="/register"
        element={
          <PublicRoute>
            <RegisterPage />
          </PublicRoute>
        }
      />
      <Route
        path="/app"
        element={
          <PrivateRoute>
            <MainApp />
          </PrivateRoute>
        }
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

function PublicRoute({ children }) {
  const { doctor } = useAuth();
  if (doctor) return <Navigate to="/app" replace />;
  return children;
}

function PrivateRoute({ children }) {
  const { doctor } = useAuth();
  if (!doctor) return <Navigate to="/login" replace />;
  return children;
}

function MainApp() {
  const { doctor, logout, authFetch } = useAuth();
  const [sessions, setSessions] = useState([]);
  const [activeSession, setActiveSession] = useState(null);
  const [activePatientData, setActivePatientData] = useState(null);
  const [newSessionLoading, setNewSessionLoading] = useState(false);
  // null | "metrics" | "history" | "patients" | "settings"
  const [activeView, setActiveView] = useState(null);

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => { fetchSessions(); }, []);

  async function fetchSessions() {
    try {
      const res = await authFetch("/sessions");
      const data = await res.json();
      setSessions(data);
    } catch (err) {
      console.error(err);
    }
  }

  function handleSelectSession(id) {
    setActiveView(null);
    setActivePatientData(null);
    setActiveSession(id);
  }

  async function startNewSession(patientDataOverride) {
    setNewSessionLoading(true);
    setActiveView(null);
    try {
      const body = patientDataOverride
        ? JSON.stringify({ patient_data: patientDataOverride })
        : "{}";
      const res = await authFetch("/sessions/new", { method: "POST", body });
      const data = await res.json();
      await fetchSessions();
      setActivePatientData(data.patient_data || null);
      setActiveSession(data.session_id);
    } catch (err) {
      console.error(err);
    } finally {
      setNewSessionLoading(false);
    }
  }

  return (
    <div className="app-container">
      <Sidebar
        sessions={sessions}
        activeSession={activeSession}
        onSelectSession={handleSelectSession}
        onNewSession={startNewSession}
        loading={newSessionLoading}
        doctor={doctor}
        onLogout={logout}
        activeView={activeView}
        onSetView={setActiveView}
      />

      <div className="main-area">
        {activeView === "metrics" ? (
          <MetricsPage />
        ) : activeView === "history" ? (
          <HistoryPage sessions={sessions} onSelectSession={handleSelectSession} />
        ) : activeView === "patients" ? (
          <PatientsPage onStartSession={startNewSession} loading={newSessionLoading} />
        ) : activeView === "settings" ? (
          <SettingsPage />
        ) : activeSession ? (
          <>
            <ChatWindow
              key={activeSession}
              sessionId={activeSession}
              onSessionUpdate={fetchSessions}
              onPatientLoaded={setActivePatientData}
            />
            <PatientPanel patientData={activePatientData} />
          </>
        ) : (
          <WelcomeScreen
            onNewSession={startNewSession}
            loading={newSessionLoading}
            doctor={doctor}
          />
        )}
      </div>
    </div>
  );
}

const PATIENT_METADATA = {
  sex: { 0: "Female", 1: "Male" },
  chest_pain_type: { 1: "Typical Angina", 2: "Atypical Angina", 3: "Non-anginal Pain", 4: "Asymptomatic" },
  fasting_blood_sugar: { 0: "False (< 120 mg/dl)", 1: "True (> 120 mg/dl)" },
  resting_ecg: { 0: "Normal", 1: "Abnormality in ST-T wave", 2: "Left ventricular hypertrophy" },
  exercise_angina: { 0: "No", 1: "Yes" },
  st_slope: { 0: "None", 1: "Upsloping", 2: "Flat", 3: "Downsloping" },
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

const DEFAULT_FORM = {
  name: "", age: 55, sex: 1, chest_pain_type: 1,
  resting_bp_s: 130, cholesterol: 200, fasting_blood_sugar: 0,
  resting_ecg: 0, max_heart_rate: 150, exercise_angina: 0,
  oldpeak: 1.0, st_slope: 1,
};

function WelcomeScreen({ onNewSession, loading, doctor }) {
  const [mode, setMode] = useState("home"); // "home" | "create"
  const [form, setForm] = useState(DEFAULT_FORM);
  const [submitting, setSubmitting] = useState(false);
  const hour = new Date().getHours();
  const greeting = hour < 12 ? "Good morning" : hour < 17 ? "Good afternoon" : "Good evening";
  const firstName = doctor.name.replace(/^Dr\.?\s*/i, "").split(" ")[0] || doctor.name;

  function handleChange(field, value) {
    setForm(f => ({ ...f, [field]: value }));
  }

  async function handleCreateSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    try {
      await onNewSession(buildPatientData(form));
    } finally {
      setSubmitting(false);
    }
  }

  if (mode === "create") {
    return (
      <div className="welcome-screen">
        <div className="wc-create-wrap">
          <button className="wc-back-btn" onClick={() => setMode("home")}>
            ← Back
          </button>
          <div className="wc-create-header">
            <div className="wc-create-icon">
              <UsersIcon size={22} color="#60a5fa" />
            </div>
            <h2>Create Patient Profile</h2>
            <p>Define your patient's clinical data and start a consultation</p>
          </div>
          <form className="wc-create-form" onSubmit={handleCreateSubmit}>
            <div className="wc-form-row wc-form-row--full">
              <div className="wc-form-field">
                <label>Patient Name</label>
                <input value={form.name} onChange={e => handleChange("name", e.target.value)} placeholder="e.g. John Smith" />
              </div>
            </div>
            <div className="wc-form-row">
              <div className="wc-form-field">
                <label>Age</label>
                <input type="number" min={30} max={77} value={form.age} onChange={e => handleChange("age", e.target.value)} />
              </div>
              <div className="wc-form-field">
                <label>Sex</label>
                <select value={form.sex} onChange={e => handleChange("sex", e.target.value)}>
                  <option value={1}>Male</option>
                  <option value={0}>Female</option>
                </select>
              </div>
              <div className="wc-form-field">
                <label>Chest Pain Type</label>
                <select value={form.chest_pain_type} onChange={e => handleChange("chest_pain_type", e.target.value)}>
                  <option value={1}>Typical Angina</option>
                  <option value={2}>Atypical Angina</option>
                  <option value={3}>Non-anginal Pain</option>
                  <option value={4}>Asymptomatic</option>
                </select>
              </div>
            </div>
            <div className="wc-form-row">
              <div className="wc-form-field">
                <label>Resting BP (mmHg)</label>
                <input type="number" min={94} max={200} value={form.resting_bp_s} onChange={e => handleChange("resting_bp_s", e.target.value)} />
              </div>
              <div className="wc-form-field">
                <label>Cholesterol (mg/dl)</label>
                <input type="number" min={0} max={600} value={form.cholesterol} onChange={e => handleChange("cholesterol", e.target.value)} />
              </div>
              <div className="wc-form-field">
                <label>Fasting Blood Sugar</label>
                <select value={form.fasting_blood_sugar} onChange={e => handleChange("fasting_blood_sugar", e.target.value)}>
                  <option value={0}>Normal (&lt; 120 mg/dl)</option>
                  <option value={1}>Elevated (&gt; 120 mg/dl)</option>
                </select>
              </div>
            </div>
            <div className="wc-form-row">
              <div className="wc-form-field">
                <label>Resting ECG</label>
                <select value={form.resting_ecg} onChange={e => handleChange("resting_ecg", e.target.value)}>
                  <option value={0}>Normal</option>
                  <option value={1}>ST-T Wave Abnormality</option>
                  <option value={2}>Left Ventricular Hypertrophy</option>
                </select>
              </div>
              <div className="wc-form-field">
                <label>Max Heart Rate (bpm)</label>
                <input type="number" min={71} max={202} value={form.max_heart_rate} onChange={e => handleChange("max_heart_rate", e.target.value)} />
              </div>
              <div className="wc-form-field">
                <label>Exercise Angina</label>
                <select value={form.exercise_angina} onChange={e => handleChange("exercise_angina", e.target.value)}>
                  <option value={0}>No</option>
                  <option value={1}>Yes</option>
                </select>
              </div>
            </div>
            <div className="wc-form-row">
              <div className="wc-form-field">
                <label>ST Depression</label>
                <input type="number" min={0} max={6.2} step={0.1} value={form.oldpeak} onChange={e => handleChange("oldpeak", e.target.value)} />
              </div>
              <div className="wc-form-field">
                <label>ST Slope</label>
                <select value={form.st_slope} onChange={e => handleChange("st_slope", e.target.value)}>
                  <option value={0}>None</option>
                  <option value={1}>Upsloping</option>
                  <option value={2}>Flat</option>
                  <option value={3}>Downsloping</option>
                </select>
              </div>
              <div className="wc-form-field wc-form-field--empty" />
            </div>
            <button type="submit" className="wc-submit-btn" disabled={submitting || loading}>
              {submitting || loading ? "Starting consultation…" : "Start Consultation →"}
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="welcome-screen">
      <div className="wc-greeting">
        <div className="wc-greeting-icon">
          <HeartIcon size={32} color="#f43f5e" />
        </div>
        <p className="wc-time-greeting">{greeting}</p>
        <h1 className="wc-name">Dr. {firstName}</h1>
        <p className="wc-tagline">Who would you like to see today?</p>
      </div>

      <div className="wc-options">
        <button
          className="wc-option-card wc-option-random"
          onClick={() => onNewSession()}
          disabled={loading}
        >
          <div className="wc-option-icon">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
              <path d="M17.5 3h3.5v3.5M13.5 10.5l7-7M3 21l6.5-6.5M6.5 3H3v3.5M3 17.5V21h3.5M21 13.5V17.5" stroke="#f43f5e" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"/>
              <circle cx="11" cy="13" r="3" stroke="#f43f5e" strokeWidth="1.8"/>
            </svg>
          </div>
          <div className="wc-option-text">
            <span className="wc-option-title">Random Patient</span>
            <span className="wc-option-desc">
              Start a session with a randomly generated patient profile
            </span>
          </div>
          <div className="wc-option-arrow">→</div>
        </button>

        <button
          className="wc-option-card wc-option-create"
          onClick={() => setMode("create")}
          disabled={loading}
        >
          <div className="wc-option-icon">
            <PlusIcon size={26} color="#60a5fa" />
          </div>
          <div className="wc-option-text">
            <span className="wc-option-title">Create Patient</span>
            <span className="wc-option-desc">
              Design a custom patient profile with specific clinical parameters
            </span>
          </div>
          <div className="wc-option-arrow">→</div>
        </button>
      </div>

      <p className="wc-hint">
        You can also pick a patient from the <strong>Patients</strong> tab in the sidebar
      </p>
    </div>
  );
}
