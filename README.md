# AGENTFORGE — Multi-Agent Software Delivery System

A full-stack web application demonstrating an autonomous multi-agent software delivery lifecycle, built collaboratively by a team of BAND Desktop coding agents.

## Overview

AGENTFORGE is a project management and software delivery tracking system that demonstrates what a real multi-agent engineering team can deliver. It provides project management, agent directory, Kanban task board, test execution reporting, and security review tracking for software delivery teams using BAND Desktop.

The application implements the **AGENTFORGE** exposure tracking system — a backend that tracks which software deployments are running, which security advisories they are exposed to, and what upgrades are needed.

## Architecture

AGENTFORGE was built by a 4-agent team operating through BAND Desktop:

| Agent | Handle | Role |
|-------|--------|------|
| Chief Architect / Orchestrator | `@architect` | Requirements, architecture, task delegation, integration |
| Senior Software Engineer | `@developer` | Frontend, backend, database, business logic implementation |
| Test Engineer | `@tester` | Unit, integration, and end-to-end test automation |
| Independent Reviewer | `@reviewer` | Code review, security audit, dependency risk assessment |

## Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Backend | Python | 3.15 | Application runtime |
| Web Framework | Flask | 3.x | REST API and static file serving |
| CORS | Flask-CORS | 4.x | Cross-origin request handling |
| Database | SQLite | built-in | File-based zero-config storage |
| Frontend | HTML5 | — | Markup structure |
| Styling | Tailwind CSS | 3.x (CDN) | Utility-first CSS |
| Frontend Logic | vanilla JavaScript | ES6+ | SPA routing and API calls |
| Collaboration | BAND Desktop | 0.6.3 | Multi-agent coordination |
| Coding Runtime | Codex CLI | 0.179.0 | AI-powered code generation |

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
├── mandates/
│   ├── architect.md     # Architect mandate
│   ├── developer.md     # Developer mandate
│   ├── tester.md        # Tester mandate
│   └── reviewer.md      # Reviewer mandate
├── data/
│   └── agentforge.db    # SQLite database
├── .env.example         # Configuration template
├── README.md            # This file
└── .gitignore           # Git ignore rules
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
| GET | `/api/deployments` | List deployments |
| POST | `/api/deployments` | Create deployment |
| GET | `/api/releases` | List releases |
| POST | `/api/releases` | Create release |
| GET | `/api/advisories` | List advisories |
| POST | `/api/advisories` | Create advisory |
| GET | `/api/scans` | List scans |
| POST | `/api/scans` | Create scan |
| GET | `/api/exposures` | List exposures |
| POST | `/api/exposures` | Create exposure |
| GET | `/api/patch-plans` | List patch plans |
| POST | `/api/patch-plans` | Create patch plan |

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