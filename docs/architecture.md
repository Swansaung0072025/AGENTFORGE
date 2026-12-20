# AGENTFORGE — Architecture Document

## 1. System Architecture

AGENTFORGE follows a client-server architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                      Client (Browser)                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │  Dashboard  │  │  Agents     │  │  Tasks / Tests /    │ │
│  │  (index.html)│ │  (agents)   │  │  Reviews views      │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
│                      vanilla JS + Tailwind                  │
└─────────────────────────────────────────────────────────────┘
                              │ HTTP/JSON
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Server (Flask)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   Routes    │  │   Models    │  │   SQLite Database   │ │
│  │  (app.py)   │  │   (SQL)     │  │  (agentforge.db)    │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 2. Technology Stack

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

## 3. Data Model

### Projects
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| name | TEXT | Project name |
| description | TEXT | Project description |
| status | TEXT | Project status (active, archived) |
| created_at | TEXT | ISO timestamp |
| updated_at | TEXT | ISO timestamp |

### Agents
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| name | TEXT | Agent display name |
| handle | TEXT (UK) | BAND handle (e.g., @architect) |
| role | TEXT | Agent role description |
| description | TEXT | Agent responsibilities |
| status | TEXT | Connection status |
| created_at | TEXT | ISO timestamp |

### Tasks
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| title | TEXT | Task title |
| description | TEXT | Task description |
| status | TEXT | todo / in_progress / done |
| priority | TEXT | low / medium / high |
| assignee_id | TEXT (FK) | References agents.id |
| assignee_handle | TEXT | BAND handle of assignee |
| dependencies | TEXT | JSON array of task IDs |
| acceptance_criteria | TEXT | Completion criteria |
| evidence | TEXT | Completion evidence |
| created_at | TEXT | ISO timestamp |
| updated_at | TEXT | ISO timestamp |

### Test Results
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| test_suite | TEXT | Test suite name (unit, integration, e2e) |
| test_name | TEXT | Test case name |
| status | TEXT | passed / failed |
| duration_ms | INTEGER | Execution duration in ms |
| error_message | TEXT | Error details if failed |
| executed_at | TEXT | ISO timestamp |
| created_at | TEXT | ISO timestamp |

### Review Findings
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| severity | TEXT | critical / high / medium / low |
| component | TEXT | Affected component |
| title | TEXT | Finding title |
| description | TEXT | Finding description |
| reproduction_steps | TEXT | Steps to reproduce |
| evidence | TEXT | Supporting evidence |
| recommended_correction | TEXT | Suggested fix |
| status | TEXT | open / closed |
| created_at | TEXT | ISO timestamp |

### Build Records
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| version | TEXT | Build version |
| status | TEXT | success / failed |
| duration_ms | INTEGER | Build duration |
| artifacts | TEXT | JSON array of artifact paths |
| created_at | TEXT | ISO timestamp |

## 4. API Design

All endpoints are under `/api/`. Responses are JSON. Errors return appropriate HTTP status codes with JSON error bodies.

## 5. Security Considerations

- No hardcoded credentials or API keys
- Input validation on all POST/PATCH endpoints
- CORS configured for same-origin access
- Review findings tracked with severity and status
- Parameterized SQL queries (SQLite3 with ? placeholders)

## 6. Deployment

The application runs as a single Flask process. For production, deploy behind a WSGI server (Gunicorn, uWSGI) with a reverse proxy (Nginx).

Database is file-based SQLite — no external database server required.

## 7. Collaboration Model

AGENTFORGE was built by 4 agents through BAND Desktop:

1. **@architect** — Requirements, architecture, task delegation
2. **@developer** — Implementation (frontend, backend, database)
3. **@tester** — Test automation and execution
4. **@reviewer** — Independent code review and security audit

All agents operated in a shared BAND room with task board tracking.
