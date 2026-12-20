"""AGENTFORGE End-to-End Tests — Simulates user journeys through the application."""
import pytest
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    import tempfile
    db_fd, app.config["DATABASE"] = tempfile.mkstemp()
    with app.test_client() as client:
        with app.app_context():
            from app import init_db
            init_db()
        yield client
    os.close(db_fd)
    os.unlink(app.config["DATABASE"])


def test_full_agent_onboarding_journey(client):
    """E2E: Onboard all 4 agents through the API."""
    agents = [
        {"name": "Architect", "handle": "@architect", "role": "Chief Architect / Orchestrator",
         "description": "Owns the entire delivery process"},
        {"name": "Developer", "handle": "@developer", "role": "Senior Software Engineer / Implementer",
         "description": "Builds the actual application"},
        {"name": "Tester", "handle": "@tester", "role": "Test Engineer / Automation Specialist",
         "description": "Proves the application works"},
        {"name": "Reviewer", "handle": "@reviewer", "role": "Independent Reviewer / Security Engineer",
         "description": "Challenges the work"},
    ]

    for agent in agents:
        rv = client.post("/api/agents", json=agent)
        assert rv.status_code == 201, f"Failed to create agent {agent['name']}"

    rv = client.get("/api/agents")
    data = json.loads(rv.data)
    assert len(data) == 4


def test_full_task_lifecycle_journey(client):
    """E2E: Complete task lifecycle from creation to completion."""
    # Create assignee agent
    client.post("/api/agents", json={
        "name": "Developer", "handle": "@developer",
        "role": "Implementer", "description": "Builds the application"
    })

    # Create task
    rv = client.post("/api/tasks", json={
        "title": "Implement user authentication",
        "description": "Add login and logout endpoints",
        "status": "todo",
        "priority": "high",
        "assignee_handle": "@developer",
        "acceptance_criteria": "Login endpoint returns JWT; logout invalidates token"
    })
    assert rv.status_code == 201
    task = json.loads(rv.data)
    task_id = task["id"]
    assert task["status"] == "todo"

    # Move to in progress
    rv = client.patch(f"/api/tasks/{task_id}", json={"status": "in_progress"})
    assert rv.status_code == 200
    assert json.loads(rv.data)["status"] == "in_progress"

    # Complete task
    rv = client.patch(f"/api/tasks/{task_id}", json={
        "status": "done",
        "evidence": "Implemented /api/auth/login and /api/auth/logout endpoints"
    })
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert data["status"] == "done"
    assert data["evidence"] is not None


def test_test_execution_journey(client):
    """E2E: Execute and record test results across suites."""
    suites = [
        ("unit", "test_api_health", "passed", 15),
        ("unit", "test_task_creation", "passed", 23),
        ("integration", "test_task_agent_assignment", "passed", 145),
        ("integration", "test_database_persistence", "failed", 210),
        ("e2e", "test_full_user_journey", "passed", 890),
    ]

    for suite, name, status, duration in suites:
        rv = client.post("/api/tests", json={
            "test_suite": suite,
            "test_name": name,
            "status": status,
            "duration_ms": duration
        })
        assert rv.status_code == 201

    rv = client.get("/api/tests")
    data = json.loads(rv.data)
    assert len(data) == 5

    passed = [t for t in data if t["status"] == "passed"]
    failed = [t for t in data if t["status"] == "failed"]
    assert len(passed) == 4
    assert len(failed) == 1


def test_security_review_journey(client):
    """E2E: Reviewer identifies and tracks security findings."""
    findings = [
        {"severity": "critical", "component": "auth", "title": "Hardcoded secret",
         "description": "API key found in source code"},
        {"severity": "high", "component": "api", "title": "Missing rate limiting",
         "description": "No rate limiting on auth endpoints"},
        {"severity": "medium", "component": "database", "title": "SQL injection risk",
         "description": "User input not parameterized in one query"},
    ]

    for finding in findings:
        rv = client.post("/api/reviews", json=finding)
        assert rv.status_code == 201

    rv = client.get("/api/reviews")
    data = json.loads(rv.data)
    assert len(data) == 3

    critical = [f for f in data if f["severity"] == "critical"]
    assert len(critical) == 1
    assert critical[0]["title"] == "Hardcoded secret"
    assert critical[0]["status"] == "open"


def test_dashboard_stats_aggregation(client):
    """E2E: Dashboard stats correctly aggregate across all entities."""
    # Create entities
    client.post("/api/projects", json={"name": "E2E Project"})
    client.post("/api/agents", json={
        "name": "Agent", "handle": "@agent", "role": "Tester",
        "description": "E2E test agent"
    })
    client.post("/api/tasks", json={"title": "Task 1", "status": "todo"})
    client.post("/api/tasks", json={"title": "Task 2", "status": "done"})
    client.post("/api/tests", json={
        "test_suite": "unit", "test_name": "test_one", "status": "passed"
    })
    client.post("/api/tests", json={
        "test_suite": "unit", "test_name": "test_two", "status": "passed"
    })
    client.post("/api/reviews", json={
        "severity": "high", "component": "security", "title": "Finding",
        "description": "A security finding"
    })

    rv = client.get("/api/stats")
    data = json.loads(rv.data)
    assert data["project_count"] >= 1
    assert data["agent_count"] >= 1
    assert data["task_count"] >= 2
    assert data["task_todo"] >= 1
    assert data["task_done"] >= 1
    assert data["test_passed"] >= 2
    assert data["review_open"] >= 1
