import React, { useState } from "react";
import { useAuth } from "../utils/AuthContext";
import { HeartIcon } from "../components/Icons";

export default function LoginPage({ onSwitchToRegister }) {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try { await login(email.trim(), password); }
    catch (err) { setError(err.message); }
    finally { setLoading(false); }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-logo">
          <HeartIcon size={44} color="#f43f5e" />
          <h1>CardioTrain AI</h1>
          <p>Doctor Training Platform</p>
        </div>
        <h2 className="auth-title">Welcome back</h2>
        <p className="auth-subtitle">Sign in to your doctor account</p>
        {error && <div className="auth-error">{error}</div>}
        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label>Email address</label>
            <input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="dr.supriya@hospital.com" required autoFocus />
          </div>
          <div className="form-group">
            <label>Password</label>
            <input type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="Enter your password" required />
          </div>
          <button type="submit" className="btn-auth" disabled={loading}>
            {loading ? "Signing in…" : "Sign In"}
          </button>
        </form>
        <div className="auth-switch">
          Don't have an account?{" "}
          <button className="link-btn" onClick={onSwitchToRegister}>Create account</button>
        </div>
      </div>
    </div>
  );
}