# AGENTFORGE — Architecture Document

## 1. System Architecture

AGENTFORGE follows a client-server architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                      Client (Browser)                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │  Dashboard  │  │  Agents     │  │  Tasks / Tests /    │ │
│  │  (index.html)│  │  (agents)   │  │  Reviews views      │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
│                      vanilla JS + Tailwind                  │
└─────────────────────────────────────────────────────────────┘
                              │ HTTP/JSON
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Server (Flask)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   Routes    │  │   Models    │  │   SQLite Database   │ │
│  │  (app.py)   │  │   (SQL)     │  │   (agentforge.db)   │ │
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

### Deployments
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| name | TEXT | Deployment name |
| version | TEXT | Software version |
| component | TEXT | Component name |
| environment | TEXT | Environment (prod, staging, etc.) |
| status | TEXT | Deployment status |
| deployed_at | TEXT | ISO timestamp |
| updated_at | TEXT | ISO timestamp |

### Releases
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| name | TEXT | Release name |
| version | TEXT | Release version |
| component | TEXT | Component name |
| status | TEXT | Release status |
| released_at | TEXT | ISO timestamp |
| updated_at | TEXT | ISO timestamp |

### Advisories
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| advisory_id | TEXT (UK) | Advisory identifier (e.g., CVE-2024-0001) |
| title | TEXT | Advisory title |
| description | TEXT | Advisory description |
| severity | TEXT | Severity level (critical, high, medium, low) |
| component | TEXT | Affected component |
| affected_version | TEXT | Affected software version |
| fixed_version | TEXT | Fixed version |
| published_at | TEXT | ISO timestamp |
| created_at | TEXT | ISO timestamp |

### Scans
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| scan_id | TEXT (UK) | Scan identifier |
| component | TEXT | Scanned component |
| target_version | TEXT | Target version |
| status | TEXT | Scan status |
| scan_type | TEXT | Scan type |
| executed_at | TEXT | ISO timestamp |
| created_at | TEXT | ISO timestamp |

### Exposures
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| advisory_id | TEXT (FK) | References advisories.id |
| deployment_id | TEXT (FK) | References deployments.id |
| component | TEXT | Component name |
| version | TEXT | Component version |
| environment | TEXT | Environment |
| status | TEXT | Exposure status |
| discovered_at | TEXT | ISO timestamp |
| fixed_by | TEXT | Fix reference |
| fix_by_date | TEXT | Fix deadline |

### Patch Plans
| Field | Type | Description |
|-------|------|-------------|
| id | TEXT (PK) | Unique identifier |
| plan_date | TEXT (UK) | Plan date |
| plan_data | TEXT | JSON array of patch items |
| created_at | TEXT | ISO timestamp |
| updated_at | TEXT | ISO timestamp |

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