# 🛡️ SentinelAI — AI-Powered Cybersecurity Platform

SentinelAI is a full-stack cybersecurity analysis platform that uses AI agents powered by **Fireworks AI** to detect threats from uploaded log files, map them to the **MITRE ATT&CK** framework, assess severity, generate incident response plans, and produce professional reports — all accessible through a premium React dashboard with an AI chat assistant.

---

## 🏗 Architecture

```
                    User
                      │
                React Dashboard (Next.js 15)
                      │
               FastAPI Backend
                      │
        ┌─────────────┴─────────────┐
        │                           │
 PostgreSQL                  AI Agent Manager
                                   │
     ┌──────────────┬──────────────┬─────────────┐
     │              │              │             │
Threat Agent   MITRE Agent   Response Agent  Report Agent
                                   │
                          Fireworks AI API
                                   │
                           AI Model Response
```

## 🤖 AI Agents

| Agent | Purpose |
|-------|---------|
| **Orchestrator** | Coordinates the full analysis pipeline |
| **Threat Detection** | Parses logs, identifies attacks with evidence |
| **MITRE Mapping** | Maps attacks to ATT&CK techniques/tactics |
| **Severity Assessment** | Classifies severity (Low/Medium/High/Critical) |
| **Incident Response** | Generates containment/eradication/recovery plans |
| **Report Generator** | Compiles executive & technical reports |
| **Chat Assistant** | Interactive Q&A about threats and incidents |

## 🖥 Frontend Pages

| Page | Description |
|------|-------------|
| **Dashboard** | Threat stats, severity chart, MITRE breakdown, recent incidents |
| **Upload** | Drag-and-drop log upload with AI analysis trigger |
| **Threats** | Timeline of all detected threats with severity filtering |
| **Incidents** | Detailed incident view with MITRE mapping and IR plan |
| **Chat** | AI-powered Q&A assistant with incident context |
| **History** | Searchable table of all past analyses |
| **Settings** | Account management and API configuration |
| **Login** | Premium auth with animated glassmorphism UI |

## 🗄 Database Tables

| Table | Purpose |
|-------|---------|
| `users` | User accounts with roles |
| `uploads` | Uploaded log file records |
| `incidents` | Security incident analysis results |
| `threats` | Individual threat detections with MITRE mapping |
| `reports` | Generated report records |
| `chats` | Chat sessions |
| `chat_messages` | Individual chat messages |

---

## 🚀 Quick Start

### Prerequisites

- **Node.js** 20+ and **npm**
- **Python** 3.12+
- **PostgreSQL** 16+ (or Docker)
- **Fireworks AI API Key** ([Get one here](https://app.fireworks.ai))

### 1. Clone & Configure

```bash
cd SentinelAI
cp .env.example .env
# Edit .env with your FIREWORKS_API_KEY and JWT_SECRET
```

### 2. Start with Docker (Recommended)

```bash
docker-compose up -d
```

This starts PostgreSQL, the FastAPI backend (port 8000), and the Next.js frontend (port 3000).

### 3. Start Locally (Alternative)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn backend.src.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Database:**
```bash
# Seed default users (admin/analyst)
python database/seed.py
```

### 4. Access

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000/api
- **API Docs:** http://localhost:8000/api/docs
- **Default Login:** admin@sentinelai.local / admin123

---

## 📁 Supported Log Formats

| Format | Examples |
|--------|---------|
| `auth.log` | SSH brute force, privilege escalation, failed logins |
| `syslog` | System events, kernel warnings, service failures |
| `apache.log` | SQL injection, XSS, directory traversal |
| `firewall.log` | Port scanning, denied connections |
| `.csv` | Structured log data |
| `.json` | Structured JSON event logs |

---

## 🔄 Analysis Workflow

1. **Upload** → User uploads a log file
2. **Parse** → File type auto-detected and preprocessed
3. **Detect** → Threat Detection Agent identifies attacks
4. **Map** → MITRE Agent maps to ATT&CK techniques
5. **Assess** → Severity Agent classifies threat levels
6. **Respond** → IR Agent generates response plan
7. **Report** → Report Agent compiles full report
8. **Display** → Dashboard shows results
9. **Chat** → User asks follow-up questions

---

## 📊 Export Formats

- **PDF** — Professional report with tables and sections (ReportLab)
- **Markdown** — Portable text format
- **JSON** — Machine-readable structured data

---

## 🛠 Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Next.js 15, TypeScript, Tailwind CSS v4, Chart.js |
| Backend | FastAPI, Python 3.12 |
| Database | PostgreSQL 16, SQLAlchemy (async) |
| AI | Fireworks AI (Llama 3.1 70B Instruct) |
| Auth | JWT (python-jose + passlib/bcrypt) |
| PDF | ReportLab |
| Container | Docker Compose |

---

## 📜 License

MIT License
