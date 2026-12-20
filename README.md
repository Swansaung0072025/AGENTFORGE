# AGENTFORGE — Multi-Agent Software Delivery System

A full-stack web application demonstrating an autonomous multi-agent software delivery lifecycle, built collaboratively by a team of BAND Desktop coding agents.

## Overview

AGENTFORGE is a project management and software delivery tracking system that demonstrates what a real multi-agent engineering team can deliver. It includes:

- **Project dashboard** — system status, stats, and overview
- **Agent directory** — connected BAND Desktop agents with roles and status
- **Task board** — Kanban-style task tracking (To Do / In Progress / Done)
- **Test execution reports** — unit, integration, and end-to-end test results
- **Independent review findings** — code review and security audit findings
- **REST API** — full CRUD API for all entities
- **Build records** — build and verification status

## Architecture

AGENTFORGE was built by a 4-agent team operating through BAND Desktop:

| Agent | Handle | Role |
|-------|--------|------|
| Chief Architect / Orchestrator | `@architect` | Requirements, architecture, task delegation, integration |
| Senior Software Engineer | `@developer` | Frontend, backend, database, business logic implementation |
| Test Engineer | `@tester` | Unit, integration, and end-to-end test automation |
| Independent Reviewer | `@reviewer` | Code review, security audit, dependency risk assessment |

## Technology Stack

- **Backend:** Python 3.15, Flask 3.x, Flask-CORS, SQLite
- **Frontend:** HTML5, Tailwind CSS (CDN), vanilla JavaScript
- **Database:** SQLite (file-based, zero-config)
- **Collaboration:** BAND Desktop v0.6.3, BAND CLI
- **Coding Runtime:** OpenAI Codex CLI (codex-app-server)

## Project Structure

```
agentforge/
├── backend/
│   ├── app.py          # Flask application with REST API
│   └── requirements.txt # Python dependencies
├── frontend/
│   ├── index.html       # Main dashboard (Tailwind CSS)
│   └── app.js           # Frontend application logic
├── tests/
│   ├── test_api.py      # API endpoint tests
│   └── test_e2e.py      # End-to-end tests
├── docs/
│   ├── requirements.md  # Product requirements
│   ├── architecture.md  # System architecture
│   ├── security-review.md # Independent security review
│   └── testing-report.md  # Test execution results
├── data/
│   └── agentforge.db    # SQLite database
├── .env.example         # Configuration template
└── README.md            # This file
```

## Installation & Running

### Prerequisites

- Python 3.10+
- pip or uv

### Quick Start

```bash
# Clone or navigate to the project
cd agentforge

# Install dependencies
pip install -r backend/requirements.txt

# Or with uv
uv pip install -r backend/requirements.txt

# Start the backend server
cd backend
python app.py

# The API will be available at http://localhost:5000
# Open http://localhost:5000 in your browser to view the dashboard
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/stats` | Dashboard statistics |
| GET | `/api/projects` | List projects |
| POST | `/api/projects` | Create project |
| GET | `/api/agents` | List agents |
| POST | `/api/agents` | Create agent |
| GET | `/api/tasks` | List tasks |
| POST | `/api/tasks` | Create task |
| PATCH | `/api/tasks/<id>` | Update task |
| GET | `/api/tests` | List test results |
| POST | `/api/tests` | Create test result |
| GET | `/api/reviews` | List review findings |
| POST | `/api/reviews` | Create review finding |
| GET | `/api/builds` | List build records |
| POST | `/api/builds` | Create build record |

## BAND Collaboration

This application was delivered through BAND Desktop with the following collaboration workflow:

1. **@architect** published requirements analysis and architecture
2. **@architect** created the task breakdown and delegated work
3. **@developer** implemented frontend and backend
4. **@tester** independently developed test strategy and executed tests
5. **@reviewer** independently reviewed code and identified security findings
6. **@developer** fixed confirmed defects
7. **@tester** reran tests and verified fixes
8. **@reviewer** performed final verification

All agents operated in a shared BAND room with task board tracking.

## Testing

```bash
cd backend
pip install pytest
pytest tests/
```

## Security

- No hardcoded credentials or API keys
- Input validation on all API endpoints
- CORS configured for same-origin access
- Review findings tracked with severity and status
- `.env.example` provided (no real secrets committed)

## License

MIT
