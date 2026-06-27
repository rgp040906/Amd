/**
 * SentinelAI — Upload Page
 *
 * Drag-and-drop log file upload with progress and analysis trigger.
 */

"use client";

import { useState, useCallback, useRef } from "react";
import { useRouter } from "next/navigation";
import api from "@/lib/api";

export default function UploadPage() {
  const [dragging, setDragging] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [uploadResult, setUploadResult] = useState<any>(null);
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [error, setError] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragging(true);
  }, []);

  const handleDragLeave = useCallback(() => setDragging(false), []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) {
      setFile(droppedFile);
      setError("");
    }
  }, []);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0];
    if (selected) {
      setFile(selected);
      setError("");
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setError("");

    try {
      const result = await api.uploadFile(file);
      setUploadResult(result);
    } catch (err: any) {
      setError(err.message || "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleAnalyze = async () => {
    if (!uploadResult?.id) return;
    setAnalyzing(true);
    setError("");

    try {
      const result = await api.analyzeUpload(uploadResult.id);
      setAnalysisResult(result);
    } catch (err: any) {
      setError(err.message || "Analysis failed");
    } finally {
      setAnalyzing(false);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  return (
    <div>
      <div style={{ marginBottom: "32px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: 800, marginBottom: "4px" }}>Upload Log File</h1>
        <p style={{ color: "var(--text-muted)", fontSize: "14px" }}>
          Upload security logs for AI-powered threat analysis
        </p>
      </div>

      {/* Error */}
      {error && (
        <div style={{ padding: "12px 16px", background: "rgba(255,59,92,0.1)", border: "1px solid rgba(255,59,92,0.3)", borderRadius: "12px", color: "var(--severity-critical)", fontSize: "13px", marginBottom: "20px" }}>
          {error}
        </div>
      )}

      {/* Dropzone */}
      {!uploadResult && (
        <div
          className={`dropzone ${dragging ? "dragging" : ""}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          id="file-dropzone"
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".log,.txt,.csv,.json,.syslog"
            onChange={handleFileSelect}
            style={{ display: "none" }}
            id="file-input"
          />

          <div style={{ fontSize: "48px", marginBottom: "16px" }}>
            {file ? "📄" : "☁️"}
          </div>

          {file ? (
            <div>
              <p style={{ fontSize: "16px", fontWeight: 600, marginBottom: "4px", color: "var(--text-primary)" }}>
                {file.name}
              </p>
              <p style={{ color: "var(--text-muted)", fontSize: "13px", marginBottom: "20px" }}>
                {formatFileSize(file.size)}
              </p>
              <button
                className="btn-primary"
                onClick={(e) => { e.stopPropagation(); handleUpload(); }}
                disabled={uploading}
                id="upload-button"
              >
                {uploading ? (
                  <>
                    <div className="spinner" style={{ borderTopColor: "white" }} />
                    Uploading...
                  </>
                ) : (
                  "Upload & Continue"
                )}
              </button>
            </div>
          ) : (
            <div>
              <p style={{ fontSize: "16px", fontWeight: 600, marginBottom: "4px", color: "var(--text-primary)" }}>
                Drag & drop your log file here
              </p>
              <p style={{ color: "var(--text-muted)", fontSize: "13px" }}>
                Supports: .log, .txt, .csv, .json, .syslog (max 50MB)
              </p>
            </div>
          )}
        </div>
      )}

      {/* Upload Success — Analyze */}
      {uploadResult && !analysisResult && (
        <div className="glass-card animate-fade-in" style={{ padding: "32px", textAlign: "center" }}>
          <div style={{ fontSize: "48px", marginBottom: "16px" }}>✅</div>
          <h3 style={{ fontSize: "18px", fontWeight: 700, marginBottom: "8px" }}>
            File Uploaded Successfully
          </h3>
          <p style={{ color: "var(--text-muted)", fontSize: "14px", marginBottom: "8px" }}>
            <strong>{uploadResult.original_name}</strong> ({formatFileSize(uploadResult.file_size)})
          </p>
          <p style={{ color: "var(--text-muted)", fontSize: "13px", marginBottom: "24px" }}>
            Detected type: <span style={{ color: "var(--accent-cyan)" }}>{uploadResult.file_type}</span>
          </p>

          <button
            className="btn-primary"
            onClick={handleAnalyze}
            disabled={analyzing}
            style={{ padding: "14px 40px", fontSize: "15px" }}
            id="analyze-button"
          >
            {analyzing ? (
              <>
                <div className="spinner" style={{ borderTopColor: "white" }} />
                Analyzing with AI... (this may take 30-60s)
              </>
            ) : (
              <>🔍 Run AI Analysis</>
            )}
          </button>
        </div>
      )}

      {/* Analysis Complete */}
      {analysisResult && (
        <div className="glass-card animate-fade-in" style={{ padding: "32px", textAlign: "center" }}>
          <div style={{ fontSize: "48px", marginBottom: "16px" }}>🎉</div>
          <h3 style={{ fontSize: "18px", fontWeight: 700, marginBottom: "8px" }}>
            Analysis Complete
          </h3>
          <div style={{ display: "flex", justifyContent: "center", gap: "16px", marginBottom: "24px", flexWrap: "wrap" }}>
            <div className="glass-card" style={{ padding: "16px 24px" }}>
              <p style={{ fontSize: "24px", fontWeight: 800, color: "var(--accent-cyan)" }}>
                {analysisResult.threats?.length || 0}
              </p>
              <p style={{ fontSize: "12px", color: "var(--text-muted)" }}>Threats Found</p>
            </div>
            <div className="glass-card" style={{ padding: "16px 24px" }}>
              <span className={`severity-badge ${analysisResult.overall_severity}`}>
                {analysisResult.overall_severity?.toUpperCase()}
              </span>
              <p style={{ fontSize: "12px", color: "var(--text-muted)", marginTop: "4px" }}>Severity</p>
            </div>
            <div className="glass-card" style={{ padding: "16px 24px" }}>
              <p style={{ fontSize: "24px", fontWeight: 800, color: "var(--accent-purple)" }}>
                {analysisResult.risk_score || 0}
              </p>
              <p style={{ fontSize: "12px", color: "var(--text-muted)" }}>Risk Score</p>
            </div>
          </div>

          <div style={{ display: "flex", gap: "12px", justifyContent: "center" }}>
            <button className="btn-primary" onClick={() => router.push(`/incidents?id=${analysisResult.id}`)}>
              View Full Report
            </button>
            <button className="btn-secondary" onClick={() => { setFile(null); setUploadResult(null); setAnalysisResult(null); }}>
              Upload Another
            </button>
          </div>
        </div>
      )}

      {/* Supported Formats */}
      <div className="glass-card" style={{ padding: "24px", marginTop: "24px" }}>
        <h3 style={{ fontSize: "14px", fontWeight: 700, marginBottom: "16px", color: "var(--text-primary)" }}>
          Supported Log Formats
        </h3>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: "12px" }}>
          {[
            { name: "auth.log", desc: "SSH & authentication logs" },
            { name: "syslog", desc: "System event logs" },
            { name: "apache.log", desc: "Web server access logs" },
            { name: "firewall.log", desc: "Firewall traffic logs" },
            { name: ".csv", desc: "Comma-separated log data" },
            { name: ".json", desc: "Structured JSON logs" },
          ].map((fmt) => (
            <div key={fmt.name} style={{ display: "flex", alignItems: "center", gap: "10px" }}>
              <span style={{ color: "var(--accent-cyan)", fontFamily: "var(--font-mono)", fontSize: "13px", fontWeight: 600 }}>
                {fmt.name}
              </span>
              <span style={{ color: "var(--text-muted)", fontSize: "12px" }}>— {fmt.desc}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
