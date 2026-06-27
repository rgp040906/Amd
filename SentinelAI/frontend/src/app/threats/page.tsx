/**
 * SentinelAI — Threats Page
 *
 * Timeline view of all detected threats with filtering.
 */

"use client";

import { useState, useEffect } from "react";
import api from "@/lib/api";

export default function ThreatsPage() {
  const [incidents, setIncidents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    const load = async () => {
      try {
        const data = await api.getIncidents(0, 100);
        setIncidents(data.incidents || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const allThreats = incidents.flatMap((inc: any) =>
    (inc.threats || []).map((t: any) => ({ ...t, incident_title: inc.title, incident_id: inc.id }))
  );

  const filtered = filter === "all" ? allThreats : allThreats.filter((t) => t.severity === filter);

  if (loading) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: "60vh" }}>
        <div className="spinner spinner-lg" />
      </div>
    );
  }

  return (
    <div>
      <div style={{ marginBottom: "32px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: 800, marginBottom: "4px" }}>Threat Timeline</h1>
        <p style={{ color: "var(--text-muted)", fontSize: "14px" }}>
          All detected threats across your analyzed logs
        </p>
      </div>

      {/* Filters */}
      <div style={{ display: "flex", gap: "8px", marginBottom: "24px", flexWrap: "wrap" }}>
        {["all", "critical", "high", "medium", "low"].map((sev) => (
          <button
            key={sev}
            onClick={() => setFilter(sev)}
            className={filter === sev ? "btn-primary" : "btn-secondary"}
            style={{ padding: "8px 16px", fontSize: "13px", textTransform: "capitalize" }}
          >
            {sev} {sev !== "all" && `(${allThreats.filter((t) => t.severity === sev).length})`}
          </button>
        ))}
      </div>

      {/* Threats Timeline */}
      {filtered.length > 0 ? (
        <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
          {filtered.map((threat, i) => (
            <div
              key={`${threat.id}-${i}`}
              className="glass-card animate-fade-in"
              style={{
                padding: "20px 24px",
                display: "flex",
                gap: "16px",
                alignItems: "flex-start",
                animationDelay: `${i * 0.05}s`,
                borderLeft: `3px solid var(--severity-${threat.severity || "unknown"})`,
              }}
            >
              <div style={{ flex: 1 }}>
                <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "8px", flexWrap: "wrap" }}>
                  <h3 style={{ fontSize: "15px", fontWeight: 700, color: "var(--text-primary)", margin: 0 }}>
                    {threat.attack_type}
                  </h3>
                  <span className={`severity-badge ${threat.severity}`}>{threat.severity}</span>
                  {threat.mitre_technique_id && (
                    <span style={{ fontSize: "12px", padding: "2px 8px", borderRadius: "6px", background: "var(--accent-cyan-dim)", color: "var(--accent-cyan)", fontFamily: "var(--font-mono)" }}>
                      {threat.mitre_technique_id}
                    </span>
                  )}
                </div>
                {threat.description && (
                  <p style={{ color: "var(--text-secondary)", fontSize: "13px", marginBottom: "8px", lineHeight: 1.5 }}>
                    {threat.description}
                  </p>
                )}
                <div style={{ display: "flex", gap: "16px", fontSize: "12px", color: "var(--text-muted)" }}>
                  {threat.source_ip && <span>🌐 {threat.source_ip}</span>}
                  {threat.confidence && <span>📊 {(threat.confidence * 100).toFixed(0)}% confidence</span>}
                  {threat.mitre_tactic && <span>🎯 {threat.mitre_tactic}</span>}
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="glass-card" style={{ padding: "60px", textAlign: "center" }}>
          <p style={{ fontSize: "40px", marginBottom: "12px" }}>🔍</p>
          <p style={{ fontSize: "16px", fontWeight: 600, marginBottom: "4px" }}>No threats found</p>
          <p style={{ color: "var(--text-muted)", fontSize: "13px" }}>Upload and analyze log files to detect threats</p>
        </div>
      )}
    </div>
  );
}
