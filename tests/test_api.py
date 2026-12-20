"""AGENTFORGE API Tests — Unit tests for all REST endpoints."""
import pytest
import json
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    # Use a temporary database for testing
    import tempfile
    db_fd, app.config["DATABASE"] = tempfile.mkstemp()
    with app.test_client() as client:
        with app.app_context():
            from app import init_db
            init_db()
        yield client
    os.close(db_fd)
    os.unlink(app.config["DATABASE"])


def test_health(client):
    """Health endpoint should return healthy status."""
    rv = client.get("/api/health")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert data["status"] == "healthy"


def test_create_and_list_projects(client):
    """Project CRUD: create then list."""
    rv = client.post("/api/projects", json={
        "name": "Test Project",
        "description": "A test project"
    })
    assert rv.status_code == 201
    data = json.loads(rv.data)
    assert data["name"] == "Test Project"

    rv = client.get("/api/projects")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert len(data) >= 1


def test_create_and_list_agents(client):
    """Agent CRUD: create then list."""
    rv = client.post("/api/agents", json={
        "name": "Test Agent",
        "handle": "@testagent",
        "role": "Tester",
        "description": "A test agent"
    })
    assert rv.status_code == 201
    data = json.loads(rv.data)
    assert data["handle"] == "@testagent"

    rv = client.get("/api/agents")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert len(data) >= 1


def test_create_and_update_task(client):
    """Task CRUD: create then update status."""
    # Create agent first for assignee
    client.post("/api/agents", json={
        "name": "Dev Agent",
        "handle": "@dev",
        "role": "Developer",
        "description": "Developer agent"
    })

    rv = client.post("/api/tasks", json={
        "title": "Test Task",
        "description": "A test task",
        "status": "todo",
        "priority": "high",
        "assignee_handle": "@dev"
    })
    assert rv.status_code == 201
    data = json.loads(rv.data)
    task_id = data["id"]
    assert data["title"] == "Test Task"
    assert data["status"] == "todo"

    # Update task
    rv = client.patch(f"/api/tasks/{task_id}", json={
        "status": "done"
    })
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert data["status"] == "done"


def test_create_test_result(client):
    """Test result creation."""
    rv = client.post("/api/tests", json={
        "test_suite": "unit",
        "test_name": "test_health_endpoint",
        "status": "passed",
        "duration_ms": 42
    })
    assert rv.status_code == 201
    data = json.loads(rv.data)
    assert data["status"] == "passed"
    assert data["test_name"] == "test_health_endpoint"

    rv = client.get("/api/tests")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert len(data) >= 1


def test_create_review_finding(client):
    """Review finding creation."""
    rv = client.post("/api/reviews", json={
        "severity": "high",
        "component": "auth",
        "title": "Missing input validation",
        "description": "User input not validated on login endpoint",
        "recommended_correction": "Add input validation middleware"
    })
    assert rv.status_code == 201
    data = json.loads(rv.data)
    assert data["severity"] == "high"
    assert data["status"] == "open"

    rv = client.get("/api/reviews")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert len(data) >= 1


def test_stats(client):
    """Stats endpoint returns all expected keys."""
    # Create some data first
    client.post("/api/projects", json={"name": "Stats Test"})
    client.post("/api/agents", json={
        "name": "Stats Agent",
        "handle": "@stats",
        "role": "Tester",
        "description": "Stats test agent"
    })
    client.post("/api/tasks", json={"title": "Stats Task", "status": "done"})
    client.post("/api/tests", json={
        "test_suite": "unit",
        "test_name": "test_stats",
        "status": "passed"
    })

    rv = client.get("/api/stats")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert "project_count" in data
    assert "agent_count" in data
    assert "task_count" in data
    assert "test_passed" in data
    assert data["project_count"] >= 1
    assert data["agent_count"] >= 1
    assert data["task_count"] >= 1
    assert data["test_passed"] >= 1


# ── Validation tests (Tester: input validation coverage) ──
def test_create_agent_missing_fields(client):
    """POST /api/agents with missing required fields returns 400."""
    rv = client.post("/api/agents", json={"name": "NoHandle"})
    assert rv.status_code == 400
    data = json.loads(rv.data)
    assert "error" in data
    assert "fields" in data


def test_create_task_missing_title(client):
    """POST /api/tasks with missing title returns 400."""
    rv = client.post("/api/tasks", json={"description": "no title"})
    assert rv.status_code == 400
    data = json.loads(rv.data)
    assert "error" in data


def test_create_task_invalid_status(client):
    """POST /api/tasks with invalid status returns 400."""
    rv = client.post("/api/tasks", json={"title": "T", "status": "not_a_status"})
    assert rv.status_code == 400
    data = json.loads(rv.data)
    assert "error" in data


def test_create_test_invalid_status(client):
    """POST /api/tests with invalid status returns 400."""
    rv = client.post("/api/tests", json={
        "test_suite": "unit",
        "test_name": "t1",
        "status": "not_a_status"
    })
    assert rv.status_code == 400
    data = json.loads(rv.data)
    assert "error" in data


def test_create_review_invalid_severity(client):
    """POST /api/reviews with invalid severity returns 400."""
    rv = client.post("/api/reviews", json={
        "severity": "extreme",
        "component": "api",
        "title": "test"
    })
    assert rv.status_code == 400
    data = json.loads(rv.data)
    assert "error" in data


def test_create_review_missing_fields(client):
    """POST /api/reviews with missing fields returns 400."""
    rv = client.post("/api/reviews", json={"severity": "high"})
    assert rv.status_code == 400
    data = json.loads(rv.data)
    assert "error" in data


def test_create_build_missing_version(client):
    """POST /api/builds with missing version returns 400."""
    rv = client.post("/api/builds", json={"status": "success"})
    assert rv.status_code == 400
    data = json.loads(rv.data)
    assert "error" in data


def test_invalid_json_body(client):
    """POST with non-JSON body returns 400."""
    rv = client.post(
        "/api/agents",
        data="not json",
        content_type="application/json"
    )
    assert rv.status_code == 400
