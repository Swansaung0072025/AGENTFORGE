# AGENTFORGE — Stage 1: Requirements and Architecture

## Overview
This stage implements the core backend API for the AGENTFORGE Multi-Agent Software Delivery System. The backend provides REST API endpoints for managing projects, agents, tasks, tests, review findings, and build records.

## Architecture

The backend is built with:
- **Python 3.15** — Application runtime
- **Flask 3.x** — Web framework for REST API
- **Flask-CORS** — Cross-origin request handling
- **SQLite** — File-based zero-config database

## Database Schema

The database includes the following tables:
- `projects` — Project records
- `agents` — Connected coding agents with roles and status
- `tasks` — Task board entries with assignees and dependencies
- `test_results` — Test execution results
- `review_findings` — Security review findings
- `build_records` — Build and verification status

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/stats` | Dashboard statistics |
| GET | `/api/projects` | List deployments |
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

## Running

```bash
cd stage-1
pip install -r requirements.txt
python app.py
```

The application will be available at `http://localhost:5000`.

## Agent Assignments

- **Architect (@architect)**: Requirements analysis, architecture design, task delegation
- **Developer (@developer)**: Backend API implementation, frontend integration
- **Tester (@tester)**: Test automation, test execution, defect reporting
- **Reviewer (@reviewer)**: Code review, security audit, dependency risks
