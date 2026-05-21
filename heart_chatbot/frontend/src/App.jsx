import React, { useState, useEffect } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./utils/AuthContext";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";
import { HeartIcon, StethoscopeIcon, ChatBubbleIcon, ChartIcon, FolderIcon } from "./components/Icons";
import "./App.css";

export default function App() {
  return (
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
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
      <Route path="/login" element={<PublicRoute><LoginPage /></PublicRoute>} />
      <Route path="/register" element={<PublicRoute><RegisterPage /></PublicRoute>} />
      <Route path="/app" element={<PrivateRoute><MainApp /></PrivateRoute>} />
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
  const [newSessionLoading, setNewSessionLoading] = useState(false);

  useEffect(() => { fetchSessions(); }, []);

  async function fetchSessions() {
    try {
      const res = await authFetch("/sessions");
      const data = await res.json();
      setSessions(data);
    } catch (err) { console.error(err); }
  }

  async function startNewSession() {
    setNewSessionLoading(true);
    try {
      const res = await authFetch("/sessions/new", { method: "POST" });
      const data = await res.json();
      await fetchSessions();
      setActiveSession(data.session_id);
    } catch (err) { console.error(err); }
    finally { setNewSessionLoading(false); }
  }

  return (
    <div className="app-container">
      <Sidebar
        sessions={sessions} activeSession={activeSession}
        onSelectSession={setActiveSession} onNewSession={startNewSession}
        loading={newSessionLoading} doctor={doctor} onLogout={logout}
      />
      <div className="chat-area">
        {activeSession
          ? <ChatWindow key={activeSession} sessionId={activeSession} onSessionUpdate={fetchSessions} />
          : <WelcomeScreen onNewSession={startNewSession} loading={newSessionLoading} doctor={doctor} />
        }
      </div>
    </div>
  );
}

function WelcomeScreen({ onNewSession, loading, doctor }) {
  const firstName = doctor.name.split(" ")[0];
  return (
    <div className="welcome-screen">
      <div className="welcome-icon"><HeartIcon size={56} color="#f43f5e" /></div>
      <h1>Welcome back, {firstName}</h1>
      <p className="welcome-subtitle">CardioTrain AI — Doctor Training Platform</p>
      <p className="welcome-desc">
        Practice clinical conversations with AI-simulated heart patients.
        Each session uses a Random Forest model trained on real cardiology data.
      </p>
      <div className="welcome-features">
        <div className="feature-card">
          <div className="feature-icon"><StethoscopeIcon size={28} color="#0d9488" /></div>
          <h3>Realistic Patients</h3>
          <p>Unique symptom profiles from real datasets</p>
        </div>
        <div className="feature-card">
          <div className="feature-icon"><ChatBubbleIcon size={28} color="#2563eb" /></div>
          <h3>Natural Dialogue</h3>
          <p>NLP-powered patient responses</p>
        </div>
        <div className="feature-card">
          <div className="feature-icon"><ChartIcon size={28} color="#7c3aed" /></div>
          <h3>Instant Feedback</h3>
          <p>AI validates your diagnosis accuracy</p>
        </div>
        <div className="feature-card">
          <div className="feature-icon"><FolderIcon size={28} color="#d97706" /></div>
          <h3>Your History</h3>
          <p>All past consultations saved privately</p>
        </div>
      </div>
      <button className="btn-primary btn-large" onClick={onNewSession} disabled={loading}>
        {loading ? "Preparing patient…" : "Start New Consultation"}
      </button>
    </div>
  );
}
