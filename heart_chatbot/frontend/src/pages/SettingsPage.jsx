import React, { useState } from "react";
import { useAuth } from "../utils/AuthContext";
import { useTheme } from "../utils/ThemeContext";
import { SunIcon, MoonIcon } from "../components/Icons";

export default function SettingsPage() {
  const { doctor, updateDoctor } = useAuth();
  const { theme, setTheme } = useTheme();

  const [name, setName] = useState(doctor.name || "");
  const [email, setEmail] = useState(doctor.email || "");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState("");
  const [error, setError] = useState("");

  async function handleSave(e) {
    e.preventDefault();
    setError("");
    setSuccess("");

    if (newPassword && newPassword !== confirmPassword) {
      setError("New passwords do not match.");
      return;
    }
    if (newPassword && newPassword.length < 6) {
      setError("New password must be at least 6 characters.");
      return;
    }
    const emailChanged = email.trim().toLowerCase() !== doctor.email.toLowerCase();
    const passwordChanged = !!newPassword;
    if ((emailChanged || passwordChanged) && !currentPassword) {
      setError("Current password is required to change your email or password.");
      return;
    }

    setSaving(true);
    try {
      await updateDoctor(
        name.trim(),
        email.trim().toLowerCase(),
        currentPassword || undefined,
        newPassword || undefined,
      );
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
      setSuccess("Profile updated successfully.");
    } catch (err) {
      setError(err.message || "Failed to update profile.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="settings-page">
      <div className="settings-inner">
        <div className="settings-header">
          <h1>Settings</h1>
          <p>Manage your profile and preferences</p>
        </div>

        {/* ── Theme Section ── */}
        <div className="settings-section">
          <div className="settings-section-title">Appearance</div>
          <div className="settings-theme-row">
            <button
              className={"settings-theme-btn" + (theme === "light" ? " active" : "")}
              onClick={() => setTheme("light")}
              type="button"
            >
              <div className="settings-theme-preview settings-theme-preview--light">
                <div className="stp-bar" />
                <div className="stp-content">
                  <div className="stp-line stp-line--dark" />
                  <div className="stp-line stp-line--dark stp-line--short" />
                </div>
              </div>
              <div className="settings-theme-label">
                <SunIcon size={13} color="currentColor" />
                Light
              </div>
            </button>

            <button
              className={"settings-theme-btn" + (theme === "dark" ? " active" : "")}
              onClick={() => setTheme("dark")}
              type="button"
            >
              <div className="settings-theme-preview settings-theme-preview--dark">
                <div className="stp-bar" />
                <div className="stp-content">
                  <div className="stp-line stp-line--light" />
                  <div className="stp-line stp-line--light stp-line--short" />
                </div>
              </div>
              <div className="settings-theme-label">
                <MoonIcon size={13} color="currentColor" />
                Dark
              </div>
            </button>
          </div>
        </div>

        {/* ── Profile Section ── */}
        <div className="settings-section">
          <div className="settings-section-title">Profile</div>
          <form className="settings-form" onSubmit={handleSave}>
            {error && <div className="settings-alert settings-alert--error">{error}</div>}
            {success && <div className="settings-alert settings-alert--success">{success}</div>}

            <div className="settings-field">
              <label>Full Name</label>
              <input
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Dr. Jane Smith"
                required
              />
            </div>

            <div className="settings-field">
              <label>Email Address</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@hospital.org"
                required
              />
            </div>

            <div className="settings-divider-row">
              <span>Change Password</span>
              <span className="settings-divider-note">Leave blank to keep current password</span>
            </div>

            <div className="settings-field">
              <label>Current Password</label>
              <input
                type="password"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                placeholder="Required to change email or password"
                autoComplete="current-password"
              />
            </div>

            <div className="settings-row-2">
              <div className="settings-field">
                <label>New Password</label>
                <input
                  type="password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  placeholder="Min. 6 characters"
                  autoComplete="new-password"
                />
              </div>
              <div className="settings-field">
                <label>Confirm New Password</label>
                <input
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="Repeat new password"
                  autoComplete="new-password"
                />
              </div>
            </div>

            <button type="submit" className="settings-save-btn" disabled={saving}>
              {saving ? "Saving…" : "Save Changes"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
