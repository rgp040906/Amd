/**
 * SentinelAI — Settings Page
 *
 * User account management, API configuration, and theme settings.
 */

"use client";

import { useState } from "react";
import { useAuth } from "@/hooks/useAuth";

export default function SettingsPage() {
  const { user, logout } = useAuth();
  const [apiUrl, setApiUrl] = useState(process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api");
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div>
      <div style={{ marginBottom: "32px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: 800, marginBottom: "4px" }}>Settings</h1>
        <p style={{ color: "var(--text-muted)", fontSize: "14px" }}>Manage your account and preferences</p>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: "20px", maxWidth: "640px" }}>
        {/* Account Info */}
        <div className="glass-card" style={{ padding: "24px" }}>
          <h3 style={{ fontSize: "16px", fontWeight: 700, marginBottom: "20px" }}>Account Information</h3>
          <div style={{ display: "grid", gridTemplateColumns: "120px 1fr", gap: "12px", alignItems: "center" }}>
            <span style={{ fontSize: "13px", color: "var(--text-muted)", fontWeight: 500 }}>Username</span>
            <span style={{ fontSize: "14px" }}>{user?.username || "—"}</span>
            <span style={{ fontSize: "13px", color: "var(--text-muted)", fontWeight: 500 }}>Email</span>
            <span style={{ fontSize: "14px" }}>{user?.email || "—"}</span>
            <span style={{ fontSize: "13px", color: "var(--text-muted)", fontWeight: 500 }}>Full Name</span>
            <span style={{ fontSize: "14px" }}>{user?.full_name || "—"}</span>
            <span style={{ fontSize: "13px", color: "var(--text-muted)", fontWeight: 500 }}>Role</span>
            <span style={{ fontSize: "14px", textTransform: "capitalize" }}>{user?.role || "—"}</span>
            <span style={{ fontSize: "13px", color: "var(--text-muted)", fontWeight: 500 }}>Member Since</span>
            <span style={{ fontSize: "14px" }}>
              {user?.created_at ? new Date(user.created_at).toLocaleDateString() : "—"}
            </span>
          </div>
        </div>

        {/* API Configuration */}
        <div className="glass-card" style={{ padding: "24px" }}>
          <h3 style={{ fontSize: "16px", fontWeight: 700, marginBottom: "20px" }}>API Configuration</h3>
          <div style={{ marginBottom: "16px" }}>
            <label style={{ display: "block", fontSize: "13px", fontWeight: 500, color: "var(--text-secondary)", marginBottom: "6px" }}>
              Backend API URL
            </label>
            <input
              type="text"
              className="input-field"
              value={apiUrl}
              onChange={(e) => setApiUrl(e.target.value)}
              id="api-url-input"
            />
          </div>
          <button className="btn-primary" onClick={handleSave} style={{ fontSize: "13px" }} id="save-settings">
            {saved ? "✅ Saved!" : "Save Configuration"}
          </button>
        </div>

        {/* About */}
        <div className="glass-card" style={{ padding: "24px" }}>
          <h3 style={{ fontSize: "16px", fontWeight: 700, marginBottom: "12px" }}>About SentinelAI</h3>
          <div style={{ fontSize: "13px", color: "var(--text-secondary)", lineHeight: 1.6 }}>
            <p style={{ marginBottom: "8px" }}>
              <strong>Version:</strong> 1.0.0
            </p>
            <p style={{ marginBottom: "8px" }}>
              SentinelAI is an AI-powered cybersecurity analysis platform that uses multiple specialized agents
              to detect threats, map them to the MITRE ATT&CK framework, assess severity, and generate
              comprehensive incident response plans.
            </p>
            <p>
              <strong>AI Model:</strong> Fireworks AI (Llama 3.1 70B Instruct)
            </p>
          </div>
        </div>

        {/* Danger Zone */}
        <div className="glass-card" style={{ padding: "24px", borderColor: "rgba(255,59,92,0.2)" }}>
          <h3 style={{ fontSize: "16px", fontWeight: 700, marginBottom: "12px", color: "var(--severity-critical)" }}>
            Danger Zone
          </h3>
          <p style={{ fontSize: "13px", color: "var(--text-muted)", marginBottom: "16px" }}>
            These actions are irreversible.
          </p>
          <button className="btn-danger" onClick={logout} id="logout-settings">
            Sign Out
          </button>
        </div>
      </div>
    </div>
  );
}
