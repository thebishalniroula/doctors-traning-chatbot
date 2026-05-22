import React, { createContext, useContext, useState, useEffect } from "react";

const AuthContext = createContext(null);

const API = import.meta.env.VITE_API || "http://localhost:5000";

export function AuthProvider({ children }) {
  const [doctor, setDoctor] = useState(null);
  const [token, setToken] = useState(() => localStorage.getItem("ct_token"));
  const [loading, setLoading] = useState(true);

  // On mount, verify stored token
  useEffect(() => {
    if (token) {
      fetch(`${API}/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      })
        .then((r) => (r.ok ? r.json() : Promise.reject()))
        .then((data) => setDoctor(data))
        .catch(() => {
          localStorage.removeItem("ct_token");
          setToken(null);
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  async function register(name, email, password) {
    const res = await fetch(`${API}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Registration failed");
    localStorage.setItem("ct_token", data.token);
    setToken(data.token);
    setDoctor(data.doctor);
    return data.doctor;
  }

  async function login(email, password) {
    const res = await fetch(`${API}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Login failed");
    localStorage.setItem("ct_token", data.token);
    setToken(data.token);
    setDoctor(data.doctor);
    return data.doctor;
  }

  function logout() {
    localStorage.removeItem("ct_token");
    setToken(null);
    setDoctor(null);
  }

  async function updateDoctor(name, email, currentPassword, newPassword) {
    const body = { name, email };
    if (currentPassword) body.current_password = currentPassword;
    if (newPassword) body.new_password = newPassword;
    const res = await authFetch("/auth/update", {
      method: "PUT",
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Update failed");
    setDoctor(data.doctor);
    if (data.token) {
      localStorage.setItem("ct_token", data.token);
      setToken(data.token);
    }
    return data.doctor;
  }

  // Authenticated fetch wrapper
  async function authFetch(url, options = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...(options.headers || {}),
      Authorization: `Bearer ${token}`,
    };
    const res = await fetch(`${API}${url}`, { ...options, headers });
    if (res.status === 401) {
      logout();
      throw new Error("Session expired. Please log in again.");
    }
    return res;
  }

  return (
    <AuthContext.Provider
      value={{ doctor, token, loading, login, register, logout, authFetch, updateDoctor }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
