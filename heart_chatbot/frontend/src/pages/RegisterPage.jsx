import React, { useState } from "react";
import { useAuth } from "../utils/AuthContext";
import { HeartIcon } from "../components/Icons";

export default function RegisterPage({ onSwitchToLogin }) {
  const { register } = useAuth();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    if (password !== confirm) { setError("Passwords do not match"); return; }
    setLoading(true);
    try { await register(name.trim(), email.trim(), password); }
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
        <h2 className="auth-title">Create your account</h2>
        <p className="auth-subtitle">Join the cardiology training platform</p>
        {error && <div className="auth-error">{error}</div>}
        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label>Full name</label>
            <input type="text" value={name} onChange={e=>setName(e.target.value)} placeholder="Dr.Supriya Shiwakoti" required autoFocus />
          </div>
          <div className="form-group">
            <label>Email address</label>
            <input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="dr.supriya@hospital.com" required />
          </div>
          <div className="form-group">
            <label>Password</label>
            <input type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="At least 6 characters" required minLength={6} />
          </div>
          <div className="form-group">
            <label>Confirm password</label>
            <input type="password" value={confirm} onChange={e=>setConfirm(e.target.value)} placeholder="Repeat your password" required />
          </div>
          <button type="submit" className="btn-auth" disabled={loading}>
            {loading ? "Creating account…" : "Create Account"}
          </button>
        </form>
        <div className="auth-switch">
          Already have an account?{" "}
          <button className="link-btn" onClick={onSwitchToLogin}>Sign in</button>
        </div>
      </div>
    </div>
  );
}