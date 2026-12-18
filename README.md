# 🛡️ CyberShield

**Real-time network security monitoring and threat detection platform.**

> 🚧 Work in progress

CyberShield monitors activity in an isolated virtual company network, detects
suspicious behavior (such as brute-force login attempts and unusual traffic),
assigns a risk score to each finding, and displays everything on a live dashboard.

In short, it is a small-scale **IDS (Intrusion Detection System)** and security
monitoring platform. The first version focuses on **detection, analysis and
reporting**. It does not block attacks.

## ✨ Features

| Feature | Description | Status |
|---|---|---|
| Lab network | Virtual company network with clients and a server | ✅ Done |
| Auth logging | Every login attempt is logged as JSON | ✅ Done |
| Monitoring | Which device connects to which IP and port | ⏳ Planned |
| Threat detection | Brute force, port scans, traffic anomalies | ⏳ Planned |
| Risk scoring | Severity level for every detected activity | ⏳ Planned |
| Real-time alerts | Instant alerts via WebSocket | ⏳ Planned |
| Dashboard | Charts and tables in an Angular UI | ⏳ Planned |

## 🧪 Example scenario

The virtual network contains three clients:

- **Client 1:** connects to the server normally
- **Client 2:** sends normal web requests
- **Client 3:** makes many failed login attempts in a short time

CyberShield analyzes the authentication logs, flags Client 3 as suspicious and
shows a high-risk alert on the dashboard.

## 🏗️ Project structure

```
CyberShield/
├── lab/            # Virtual company network (server + clients)
│   └── company-server/
├── backend/        # FastAPI backend and detection engine
├── frontend/       # Angular dashboard
├── simulator/      # Synthetic event generator for the public demo
└── docs/           # Architecture and documentation
```

## 🧰 Tech stack

**Backend:** Python, FastAPI, SQLAlchemy, PostgreSQL, WebSocket
**Frontend:** Angular, TypeScript, Chart.js
**Infrastructure:** Docker, Docker Compose, Nginx, GitHub Actions

## 🚀 Getting started

### Run the lab network with Docker (recommended)

Requirements: [Docker Desktop](https://www.docker.com/products/docker-desktop/)

```bash
cd lab
docker compose up --build
```

This starts an isolated virtual company network (`172.28.0.0/24`):

| Container | IP | Role |
|---|---|---|
| company-server | 172.28.0.10 | Intranet server with JSON auth logging |
| client-1 | 172.28.0.11 | Normal employee (periodic logins) |
| client-2 | 172.28.0.12 | Normal web browsing |
| client-3 | 172.28.0.13 | Brute-force attacker (lab only) |

Logs are written to `lab/logs/auth.log`.
Swagger UI is available at http://127.0.0.1:8000/docs.

Stop everything with:

```bash
docker compose down
```

## ⚠️ Security notice

All tests and attack simulations run **only inside this project's isolated
Docker network** and target **only our own lab server**.
The credentials in the lab server are fake and exist for demonstration purposes only.
Do not use this project against systems you do not own or have explicit
permission to test.