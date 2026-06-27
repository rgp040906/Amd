/**
 * SentinelAI — History Page
 *
 * Paginated table of all past analyses with search and quick actions.
 */

"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import api from "@/lib/api";

export default function HistoryPage() {
  const [uploads, setUploads] = useState<any[]>([]);
  const [incidents, setIncidents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const router = useRouter();

  useEffect(() => {
    const load = async () => {
      try {
        const [uploadData, incidentData] = await Promise.all([
          api.getUploads(0, 100),
          api.getIncidents(0, 100),
        ]);
        setUploads(uploadData.uploads || []);
        setIncidents(incidentData.incidents || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const combined = uploads.map((upload) => {
    const incident = incidents.find((inc: any) => inc.upload_id === upload.id);
    return { ...upload, incident };
  });

  const filtered = search
    ? combined.filter(
        (item) =>
          item.original_name?.toLowerCase().includes(search.toLowerCase()) ||
          item.incident?.title?.toLowerCase().includes(search.toLowerCase())
      )
    : combined;

  if (loading) {
    return <div style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: "60vh" }}><div className="spinner spinner-lg" /></div>;
  }

  return (
    <div>
      <div style={{ marginBottom: "32px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: 800, marginBottom: "4px" }}>Analysis History</h1>
        <p style={{ color: "var(--text-muted)", fontSize: "14px" }}>Browse all past uploads and analyses</p>
      </div>

      {/* Search */}
      <div style={{ marginBottom: "20px" }}>
        <input
          type="text"
          className="input-field"
          placeholder="Search by filename or incident title..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          style={{ maxWidth: "400px" }}
          id="history-search"
        />
      </div>

      {/* Table */}
      <div className="glass-card" style={{ padding: "4px" }}>
        <table className="data-table">
          <thead>
            <tr>
              <th>File Name</th>
              <th>Type</th>
              <th>Size</th>
              <th>Status</th>
              <th>Severity</th>
              <th>Threats</th>
              <th>Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filtered.length > 0 ? (
              filtered.map((item) => (
                <tr key={item.id}>
                  <td style={{ fontWeight: 500, color: "var(--text-primary)" }}>
                    {item.original_name}
                  </td>
                  <td>
                    <span style={{ fontFamily: "var(--font-mono)", fontSize: "12px", color: "var(--accent-cyan)" }}>
                      {item.file_type}
                    </span>
                  </td>
                  <td style={{ fontSize: "13px" }}>
                    {item.file_size < 1024 * 1024
                      ? `${(item.file_size / 1024).toFixed(1)} KB`
                      : `${(item.file_size / (1024 * 1024)).toFixed(1)} MB`}
                  </td>
                  <td>
                    <span
                      style={{
                        fontSize: "12px",
                        padding: "2px 8px",
                        borderRadius: "6px",
                        textTransform: "capitalize",
                        background:
                          item.status === "completed"
                            ? "rgba(0,230,118,0.15)"
                            : item.status === "failed"
                            ? "rgba(255,59,92,0.15)"
                            : "rgba(255,181,71,0.15)",
                        color:
                          item.status === "completed"
                            ? "var(--severity-low)"
                            : item.status === "failed"
                            ? "var(--severity-critical)"
                            : "var(--severity-medium)",
                      }}
                    >
                      {item.status}
                    </span>
                  </td>
                  <td>
                    {item.incident ? (
                      <span className={`severity-badge ${item.incident.overall_severity}`} style={{ fontSize: "10px", padding: "2px 8px" }}>
                        {item.incident.overall_severity}
                      </span>
                    ) : (
                      <span style={{ color: "var(--text-muted)", fontSize: "12px" }}>—</span>
                    )}
                  </td>
                  <td>{item.incident?.threats?.length || "—"}</td>
                  <td style={{ fontSize: "13px", color: "var(--text-muted)" }}>
                    {new Date(item.created_at).toLocaleString()}
                  </td>
                  <td>
                    {item.incident ? (
                      <button
                        className="btn-secondary"
                        onClick={() => router.push(`/incidents?id=${item.incident.id}`)}
                        style={{ fontSize: "11px", padding: "4px 10px" }}
                      >
                        View
                      </button>
                    ) : item.status === "pending" ? (
                      <button
                        className="btn-primary"
                        onClick={() => router.push("/upload")}
                        style={{ fontSize: "11px", padding: "4px 10px" }}
                      >
                        Analyze
                      </button>
                    ) : null}
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={8} style={{ textAlign: "center", padding: "40px", color: "var(--text-muted)" }}>
                  {search ? "No matching results" : "No uploads yet"}
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
