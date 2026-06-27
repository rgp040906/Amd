/**
 * SentinelAI — Incidents Page
 *
 * Lists incidents with expandable detail view showing threats, MITRE mapping, and IR plan.
 */

"use client";

import { useState, useEffect, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import api from "@/lib/api";

function IncidentsContent() {
  const [incidents, setIncidents] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState(false);
  const searchParams = useSearchParams();
  const router = useRouter();

  useEffect(() => {
    const load = async () => {
      try {
        const data = await api.getIncidents(0, 100);
        setIncidents(data.incidents || []);

        const idParam = searchParams.get("id");
        if (idParam) {
          const detail = await api.getIncident(parseInt(idParam));
          setSelected(detail);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [searchParams]);

  const handleSelect = async (id: number) => {
    try {
      const detail = await api.getIncident(id);
      setSelected(detail);
    } catch (err) {
      console.error(err);
    }
  };

  const handleExport = async (format: string) => {
    if (!selected) return;
    setExporting(true);
    try {
      const report = await api.generateReport(selected.id, "full", format);
      const blob = await api.downloadReport(report.id);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `SentinelAI_Report_${selected.id}.${format === "markdown" ? "md" : format}`;
      document.body.appendChild(a);
      a.click();
      setTimeout(() => {
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      }, 100);
    } catch (err: any) {
      console.error(err);
    } finally {
      setExporting(false);
    }
  };

  const parseJsonSafe = (str: string | null) => {
    if (!str) return [];
    try { return JSON.parse(str); } catch { return []; }
  };

  if (loading) {
    return <div style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: "60vh" }}><div className="spinner spinner-lg" /></div>;
  }

  return (
    <div>
      <div style={{ marginBottom: "32px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: 800, marginBottom: "4px" }}>Incident Reports</h1>
        <p style={{ color: "var(--text-muted)", fontSize: "14px" }}>Detailed analysis of security incidents</p>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: selected ? "350px 1fr" : "1fr", gap: "20px" }}>
        {/* Incident List */}
        <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
          {incidents.length > 0 ? incidents.map((inc) => (
            <div
              key={inc.id}
              className="glass-card"
              onClick={() => handleSelect(inc.id)}
              style={{
                padding: "16px 20px",
                cursor: "pointer",
                borderLeft: selected?.id === inc.id ? "3px solid var(--accent-cyan)" : "3px solid transparent",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "6px" }}>
                <h4 style={{ fontSize: "14px", fontWeight: 600, color: "var(--text-primary)", margin: 0 }}>
                  {inc.title?.substring(0, 40) || "Untitled"}
                </h4>
                <span className={`severity-badge ${inc.overall_severity}`} style={{ fontSize: "10px", padding: "2px 8px" }}>
                  {inc.overall_severity}
                </span>
              </div>
              <p style={{ fontSize: "12px", color: "var(--text-muted)" }}>
                {inc.threats?.length || 0} threats · {new Date(inc.created_at).toLocaleDateString()}
              </p>
            </div>
          )) : (
            <div className="glass-card" style={{ padding: "40px", textAlign: "center" }}>
              <p style={{ color: "var(--text-muted)" }}>No incidents yet</p>
            </div>
          )}
        </div>

        {/* Detail View */}
        {selected && (
          <div className="glass-card animate-fade-in" style={{ padding: "28px" }}>
            {/* Header */}
            <div style={{ marginBottom: "24px" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "12px" }}>
                <h2 style={{ fontSize: "20px", fontWeight: 800 }}>{selected.title}</h2>
                <div style={{ display: "flex", gap: "8px" }}>
                  {["pdf", "markdown", "json"].map((fmt) => (
                    <button key={fmt} className="btn-secondary" onClick={() => handleExport(fmt)} disabled={exporting} style={{ fontSize: "12px", padding: "6px 12px", textTransform: "uppercase" }}>
                      {fmt}
                    </button>
                  ))}
                </div>
              </div>
              <div style={{ display: "flex", gap: "12px", flexWrap: "wrap" }}>
                <span className={`severity-badge ${selected.overall_severity}`}>{selected.overall_severity}</span>
                <span style={{ fontSize: "13px", color: "var(--text-muted)" }}>
                  Risk Score: <strong style={{ color: "var(--text-primary)" }}>{selected.risk_score || 0}/100</strong>
                </span>
                <span style={{ fontSize: "13px", color: "var(--text-muted)", textTransform: "capitalize" }}>
                  Status: {selected.status}
                </span>
              </div>
            </div>

            {/* Summary */}
            {selected.summary && (
              <div style={{ marginBottom: "24px" }}>
                <h3 style={{ fontSize: "14px", fontWeight: 700, marginBottom: "8px", color: "var(--accent-cyan)" }}>Executive Summary</h3>
                <p style={{ fontSize: "13px", color: "var(--text-secondary)", lineHeight: 1.6 }}>{selected.summary}</p>
              </div>
            )}

            {/* Threats */}
            {selected.threats?.length > 0 && (
              <div style={{ marginBottom: "24px" }}>
                <h3 style={{ fontSize: "14px", fontWeight: 700, marginBottom: "12px", color: "var(--accent-cyan)" }}>
                  Detected Threats ({selected.threats.length})
                </h3>
                {selected.threats.map((t: any, i: number) => (
                  <div key={i} style={{ padding: "12px 16px", background: "rgba(15,23,42,0.5)", borderRadius: "10px", marginBottom: "8px", borderLeft: `2px solid var(--severity-${t.severity})` }}>
                    <div style={{ display: "flex", alignItems: "center", gap: "8px", marginBottom: "4px" }}>
                      <span style={{ fontWeight: 600, fontSize: "13px" }}>{t.attack_type}</span>
                      <span className={`severity-badge ${t.severity}`} style={{ fontSize: "10px", padding: "1px 6px" }}>{t.severity}</span>
                      {t.mitre_technique_id && (
                        <span style={{ fontSize: "11px", fontFamily: "var(--font-mono)", color: "var(--accent-cyan)" }}>{t.mitre_technique_id}</span>
                      )}
                    </div>
                    {t.description && <p style={{ fontSize: "12px", color: "var(--text-muted)", marginTop: "4px" }}>{t.description}</p>}
                  </div>
                ))}
              </div>
            )}

            {/* Incident Response */}
            {["containment_steps", "eradication_steps", "recovery_steps", "recommendations"].map((key) => {
              const items = parseJsonSafe(selected[key]);
              if (!items.length) return null;
              const label = key.replace("_steps", "").replace("_", " ");
              return (
                <div key={key} style={{ marginBottom: "20px" }}>
                  <h3 style={{ fontSize: "14px", fontWeight: 700, marginBottom: "8px", color: "var(--accent-cyan)", textTransform: "capitalize" }}>
                    {label}
                  </h3>
                  <ul style={{ paddingLeft: "20px", margin: 0 }}>
                    {items.map((item: string, i: number) => (
                      <li key={i} style={{ fontSize: "13px", color: "var(--text-secondary)", marginBottom: "4px", lineHeight: 1.5 }}>
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}

export default function IncidentsPage() {
  return (
    <Suspense fallback={<div style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: "60vh" }}><div className="spinner spinner-lg" /></div>}>
      <IncidentsContent />
    </Suspense>
  );
}
