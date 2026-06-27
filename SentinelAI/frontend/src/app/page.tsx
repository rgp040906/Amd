/**
 * SentinelAI — Dashboard Page
 *
 * Main landing page showing threat stats, charts, and recent activity.
 */

"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";
import {
  Chart as ChartJS,
  ArcElement,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from "chart.js";
import { Doughnut, Bar } from "react-chartjs-2";

ChartJS.register(
  ArcElement,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

interface DashboardStats {
  total_incidents: number;
  critical_alerts: number;
  high_alerts: number;
  medium_alerts: number;
  low_alerts: number;
  total_threats: number;
  recent_uploads: number;
  mitre_techniques: Array<{ technique_id: string; technique_name: string; tactic: string; count: number }>;
  severity_distribution: Record<string, number>;
  recent_incidents: any[];
}

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const { user, isAuthenticated, loading: authLoading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (authLoading) return;

    if (!isAuthenticated) {
      router.push("/login");
      return;
    }

    const fetchStats = async () => {
      try {
        const data = await api.getDashboardStats();
        setStats(data);
      } catch (err) {
        console.error("Failed to load dashboard stats:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, [isAuthenticated, authLoading, router]);

  if (loading) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: "60vh" }}>
        <div className="spinner spinner-lg" />
      </div>
    );
  }

  const statCards = [
    { label: "Total Threats", value: stats?.total_threats || 0, cls: "cyan", icon: "🎯" },
    { label: "Critical Alerts", value: stats?.critical_alerts || 0, cls: "critical", icon: "🔴" },
    { label: "High Alerts", value: stats?.high_alerts || 0, cls: "high", icon: "🟠" },
    { label: "Recent Uploads", value: stats?.recent_uploads || 0, cls: "purple", icon: "📁" },
  ];

  const severityChartData = {
    labels: ["Critical", "High", "Medium", "Low"],
    datasets: [
      {
        data: [
          stats?.critical_alerts || 0,
          stats?.high_alerts || 0,
          stats?.medium_alerts || 0,
          stats?.low_alerts || 0,
        ],
        backgroundColor: [
          "rgba(255, 59, 92, 0.8)",
          "rgba(255, 107, 53, 0.8)",
          "rgba(255, 181, 71, 0.8)",
          "rgba(0, 230, 118, 0.8)",
        ],
        borderColor: [
          "rgba(255, 59, 92, 1)",
          "rgba(255, 107, 53, 1)",
          "rgba(255, 181, 71, 1)",
          "rgba(0, 230, 118, 1)",
        ],
        borderWidth: 2,
      },
    ],
  };

  const mitreChartData = {
    labels: (stats?.mitre_techniques || []).map((t) => t.technique_id).slice(0, 8),
    datasets: [
      {
        label: "Occurrences",
        data: (stats?.mitre_techniques || []).map((t) => t.count).slice(0, 8),
        backgroundColor: "rgba(0, 212, 255, 0.6)",
        borderColor: "rgba(0, 212, 255, 1)",
        borderWidth: 1,
        borderRadius: 6,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { labels: { color: "#94a3b8", font: { family: "Inter" } } },
    },
    scales: {
      x: { ticks: { color: "#64748b" }, grid: { color: "rgba(148,163,184,0.05)" } },
      y: { ticks: { color: "#64748b" }, grid: { color: "rgba(148,163,184,0.08)" } },
    },
  };

  return (
    <div>
      {/* Header */}
      <div style={{ marginBottom: "32px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: 800, marginBottom: "4px" }}>
          Welcome back, <span style={{ background: "var(--gradient-accent)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>{user?.full_name || user?.username}</span>
        </h1>
        <p style={{ color: "var(--text-muted)", fontSize: "14px" }}>
          Here&apos;s your security overview
        </p>
      </div>

      {/* Stat Cards */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))", gap: "20px", marginBottom: "32px" }}>
        {statCards.map((card, i) => (
          <div key={card.label} className={`glass-card stat-card ${card.cls} animate-fade-in stagger-${i + 1}`}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
              <div>
                <p style={{ color: "var(--text-muted)", fontSize: "13px", fontWeight: 500, marginBottom: "8px" }}>
                  {card.label}
                </p>
                <p style={{ fontSize: "36px", fontWeight: 800, margin: 0, lineHeight: 1 }}>
                  {card.value}
                </p>
              </div>
              <span style={{ fontSize: "28px" }}>{card.icon}</span>
            </div>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px", marginBottom: "32px" }}>
        {/* Severity Distribution */}
        <div className="glass-card" style={{ padding: "24px" }}>
          <h3 style={{ fontSize: "16px", fontWeight: 700, marginBottom: "20px", color: "var(--text-primary)" }}>
            Severity Distribution
          </h3>
          <div style={{ height: "260px", display: "flex", justifyContent: "center" }}>
            <Doughnut
              data={severityChartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: { position: "bottom", labels: { color: "#94a3b8", padding: 16, font: { family: "Inter" } } },
                },
                cutout: "65%",
              }}
            />
          </div>
        </div>

        {/* MITRE Techniques */}
        <div className="glass-card" style={{ padding: "24px" }}>
          <h3 style={{ fontSize: "16px", fontWeight: 700, marginBottom: "20px", color: "var(--text-primary)" }}>
            Top MITRE ATT&CK Techniques
          </h3>
          <div style={{ height: "260px" }}>
            {(stats?.mitre_techniques?.length || 0) > 0 ? (
              <Bar data={mitreChartData} options={chartOptions} />
            ) : (
              <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100%", color: "var(--text-muted)" }}>
                No MITRE data yet. Upload and analyze a log file to get started.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Recent Incidents Table */}
      <div className="glass-card" style={{ padding: "24px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "16px" }}>
          <h3 style={{ fontSize: "16px", fontWeight: 700, color: "var(--text-primary)" }}>
            Recent Incidents
          </h3>
          <button className="btn-secondary" onClick={() => router.push("/incidents")} style={{ fontSize: "13px", padding: "6px 16px" }}>
            View All
          </button>
        </div>

        {(stats?.recent_incidents?.length || 0) > 0 ? (
          <table className="data-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Severity</th>
                <th>Status</th>
                <th>Threats</th>
                <th>Date</th>
              </tr>
            </thead>
            <tbody>
              {stats?.recent_incidents?.map((incident: any) => (
                <tr
                  key={incident.id}
                  onClick={() => router.push(`/incidents?id=${incident.id}`)}
                  style={{ cursor: "pointer" }}
                >
                  <td style={{ fontWeight: 500, color: "var(--text-primary)" }}>
                    {incident.title?.substring(0, 60) || "Untitled"}
                  </td>
                  <td>
                    <span className={`severity-badge ${incident.overall_severity}`}>
                      {incident.overall_severity}
                    </span>
                  </td>
                  <td style={{ textTransform: "capitalize" }}>{incident.status}</td>
                  <td>{incident.threats?.length || 0}</td>
                  <td style={{ color: "var(--text-muted)", fontSize: "13px" }}>
                    {new Date(incident.created_at).toLocaleDateString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div style={{ textAlign: "center", padding: "40px", color: "var(--text-muted)" }}>
            <p style={{ fontSize: "40px", marginBottom: "12px" }}>📊</p>
            <p style={{ fontSize: "16px", fontWeight: 600, marginBottom: "4px" }}>No incidents yet</p>
            <p style={{ fontSize: "13px" }}>Upload a log file to start your first analysis</p>
            <button className="btn-primary" onClick={() => router.push("/upload")} style={{ marginTop: "16px" }}>
              Upload Log File
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
