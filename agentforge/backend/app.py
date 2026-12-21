"""AGENTFORGE — Multi-Agent Software Delivery System
Flask backend with REST API and SQLite database.
"""
import os
import json
import sqlite3
from datetime import datetime, timezone
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

DATABASE = os.path.join(os.path.dirname(__file__), "..", "data", "agentforge.db")


def get_db():
    db_path = app.config.get("DATABASE", DATABASE)
    db = sqlite3.connect(db_path, check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    """Initialize the database with required tables."""
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    db = get_db()
    cursor = db.cursor()

    # Projects table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # Agents table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agents (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            handle TEXT NOT NULL UNIQUE,
            role TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'connected',
            created_at TEXT NOT NULL
        )
    """)

    # Tasks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'todo',
            priority TEXT DEFAULT 'medium',
            assignee_id TEXT,
            assignee_handle TEXT,
            dependencies TEXT DEFAULT '[]',
            acceptance_criteria TEXT,
            evidence TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (assignee_id) REFERENCES agents(id)
        )
    """)

    # Test results table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS test_results (
            id TEXT PRIMARY KEY,
            test_suite TEXT NOT NULL,
            test_name TEXT NOT NULL,
            status TEXT NOT NULL,
            duration_ms INTEGER,
            error_message TEXT,
            executed_at TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Review findings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS review_findings (
            id TEXT PRIMARY KEY,
            severity TEXT NOT NULL,
            component TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            reproduction_steps TEXT,
            evidence TEXT,
            recommended_correction TEXT,
            status TEXT DEFAULT 'open',
            created_at TEXT NOT NULL
        )
    """)

    # Build records table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS build_records (
            id TEXT PRIMARY KEY,
            version TEXT NOT NULL,
            status TEXT NOT NULL,
            duration_ms INTEGER,
            artifacts TEXT DEFAULT '[]',
            created_at TEXT NOT NULL
        )
    """)

    db.commit()
    db.close()


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def generate_id():
    import uuid
    return str(uuid.uuid4())


# ── Validation helpers ──
def require_fields(data, fields):
    """Return (None, None) if all required fields present, else (error_dict, 400)."""
    missing = [f for f in fields if not data.get(f)]
    if missing:
        return {"error": "missing required fields", "fields": missing}, 400
    return None, None


VALID_TASK_STATUS = {"todo", "in_progress", "done"}
VALID_TEST_STATUS = {"passed", "failed"}
VALID_REVIEW_SEVERITY = {"critical", "high", "medium", "low"}
VALID_REVIEW_STATUS = {"open", "closed"}
VALID_BUILD_STATUS = {"success", "failed"}


def validate_task(data):
    err, code = require_fields(data, ["title"])
    if err:
        return err, code
    status = data.get("status", "todo")
    if status not in VALID_TASK_STATUS:
        return {"error": "invalid status", "allowed": sorted(VALID_TASK_STATUS)}, 400
    return None, None


def validate_test(data):
    err, code = require_fields(data, ["test_suite", "test_name", "status"])
    if err:
        return err, code
    if data["status"] not in VALID_TEST_STATUS:
        return {"error": "invalid status", "allowed": sorted(VALID_TEST_STATUS)}, 400
    return None, None


def validate_review(data):
    err, code = require_fields(data, ["severity", "component", "title"])
    if err:
        return err, code
    if data["severity"] not in VALID_REVIEW_SEVERITY:
        return {"error": "invalid severity", "allowed": sorted(VALID_REVIEW_SEVERITY)}, 400
    return None, None


def validate_build(data):
    err, code = require_fields(data, ["version"])
    if err:
        return err, code
    status = data.get("status", "success")
    if status not in VALID_BUILD_STATUS:
        return {"error": "invalid status", "allowed": sorted(VALID_BUILD_STATUS)}, 400
    return None, None


# ── Routes ──
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "service": "agentforge", "timestamp": now_iso()})


# ── Projects ──
@app.route("/api/projects", methods=["GET"])
def list_projects():
    db = get_db()
    rows = db.execute("SELECT * FROM projects ORDER BY created_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/projects", methods=["POST"])
def create_project():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    pid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        "INSERT INTO projects (id, name, description, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        (pid, data.get("name", "AGENTFORGE"), data.get("description", ""), "active", now, now),
    )
    db.commit()
    row = db.execute("SELECT * FROM projects WHERE id = ?", (pid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Agents ──
@app.route("/api/agents", methods=["GET"])
def list_agents():
    db = get_db()
    rows = db.execute("SELECT * FROM agents ORDER BY role, name").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/agents", methods=["POST"])
def create_agent():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = require_fields(data, ["name", "handle", "role"])
    if err:
        return jsonify(err), code
    aid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        "INSERT INTO agents (id, name, handle, role, description, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            aid,
            data.get("name", ""),
            data.get("handle", ""),
            data.get("role", ""),
            data.get("description", ""),
            data.get("status", "connected"),
            now,
        ),
    )
    db.commit()
    row = db.execute("SELECT * FROM agents WHERE id = ?", (aid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Tasks ──
@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    db = get_db()
    rows = db.execute("SELECT * FROM tasks ORDER BY created_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = validate_task(data)
    if err:
        return jsonify(err), code
    tid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO tasks
           (id, title, description, status, priority, assignee_id, assignee_handle,
            dependencies, acceptance_criteria, evidence, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            tid,
            data.get("title", ""),
            data.get("description", ""),
            data.get("status", "todo"),
            data.get("priority", "medium"),
            data.get("assignee_id"),
            data.get("assignee_handle"),
            json.dumps(data.get("dependencies", [])),
            data.get("acceptance_criteria"),
            data.get("evidence"),
            now,
            now,
        ),
    )
    db.commit()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (tid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


@app.route("/api/tasks/<task_id>", methods=["PATCH"])
def update_task(task_id):
    data = request.get_json()
    now = now_iso()
    db = get_db()
    fields = []
    values = []
    for key in ("title", "description", "status", "priority", "assignee_id", "assignee_handle",
                "dependencies", "acceptance_criteria", "evidence"):
        if key in data:
            fields.append(f"{key} = ?")
            if key == "dependencies":
                values.append(json.dumps(data[key]))
            else:
                values.append(data[key])
    fields.append("updated_at = ?")
    values.append(now)
    values.append(task_id)
    db.execute(f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?", values)
    db.commit()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    db.close()
    if row is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(row))


# ── Test Results ──
@app.route("/api/tests", methods=["GET"])
def list_tests():
    db = get_db()
    rows = db.execute("SELECT * FROM test_results ORDER BY executed_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/tests", methods=["POST"])
def create_test():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = validate_test(data)
    if err:
        return jsonify(err), code
    tid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO test_results
           (id, test_suite, test_name, status, duration_ms, error_message, executed_at, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            tid,
            data.get("test_suite", ""),
            data.get("test_name", ""),
            data.get("status", ""),
            data.get("duration_ms"),
            data.get("error_message"),
            now,
            now,
        ),
    )
    db.commit()
    row = db.execute("SELECT * FROM test_results WHERE id = ?", (tid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Review Findings ──
@app.route("/api/reviews", methods=["GET"])
def list_reviews():
    db = get_db()
    rows = db.execute("SELECT * FROM review_findings ORDER BY created_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/reviews", methods=["POST"])
def create_review():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = validate_review(data)
    if err:
        return jsonify(err), code
    rid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO review_findings
           (id, severity, component, title, description, reproduction_steps,
            evidence, recommended_correction, status, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            rid,
            data.get("severity", ""),
            data.get("component", ""),
            data.get("title", ""),
            data.get("description", ""),
            data.get("reproduction_steps"),
            data.get("evidence"),
            data.get("recommended_correction"),
            data.get("status", "open"),
            now,
        ),
    )
    db.commit()
    row = db.execute("SELECT * FROM review_findings WHERE id = ?", (rid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Build Records ──
@app.route("/api/builds", methods=["GET"])
def list_builds():
    db = get_db()
    rows = db.execute("SELECT * FROM build_records ORDER BY created_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/builds", methods=["POST"])
def create_build():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = validate_build(data)
    if err:
        return jsonify(err), code
    bid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO build_records
           (id, version, status, duration_ms, artifacts, created_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            bid,
            data.get("version", "1.0.0"),
            data.get("status", "success"),
            data.get("duration_ms"),
            json.dumps(data.get("artifacts", [])),
            now,
        ),
    )
    db.commit()
    row = db.execute("SELECT * FROM build_records WHERE id = ?", (bid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Dashboard stats ──
@app.route("/api/stats", methods=["GET"])
def stats():
    db = get_db()
    stats = {}
    stats["project_count"] = db.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
    stats["agent_count"] = db.execute("SELECT COUNT(*) FROM agents").fetchone()[0]
    stats["task_count"] = db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    stats["task_todo"] = db.execute("SELECT COUNT(*) FROM tasks WHERE status = 'todo'").fetchone()[0]
    stats["task_in_progress"] = db.execute("SELECT COUNT(*) FROM tasks WHERE status = 'in_progress'").fetchone()[0]
    stats["task_done"] = db.execute("SELECT COUNT(*) FROM tasks WHERE status = 'done'").fetchone()[0]
    stats["test_passed"] = db.execute("SELECT COUNT(*) FROM test_results WHERE status = 'passed'").fetchone()[0]
    stats["test_failed"] = db.execute("SELECT COUNT(*) FROM test_results WHERE status = 'failed'").fetchone()[0]
    stats["review_open"] = db.execute("SELECT COUNT(*) FROM review_findings WHERE status = 'open'").fetchone()[0]
    stats["review_closed"] = db.execute("SELECT COUNT(*) FROM review_findings WHERE status = 'closed'").fetchone()[0]
    db.close()
    return jsonify(stats)


if __name__ == "__main__":
    init_db()
    # Seed demo data
    db = get_db()
    if db.execute("SELECT COUNT(*) FROM agents").fetchone()[0] == 0:
        now = now_iso()
        agents = [
            ("arch-001", "Architect", "@architect", "Chief Architect / Orchestrator",
             "Owns the entire delivery process. Requirements, architecture, task delegation, integration.", "connected", now),
            ("dev-001", "Developer", "@developer", "Senior Software Engineer / Implementer",
             "Builds the actual application. Frontend, backend, database, business logic.", "connected", now),
            ("qa-001", "Test Engineer", "@tester", "Test Engineer / Automation Specialist",
             "Proves the application works. Unit, integration, end-to-end tests.", "connected", now),
            ("rev-001", "Reviewer", "@reviewer", "Independent Reviewer / Security Engineer",
             "Challenges the work. Code review, security audit, dependency risks.", "connected", now),
        ]
        db.executemany(
            "INSERT INTO agents (id, name, handle, role, description, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            agents,
        )
    if db.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 0:
        now = now_iso()
        db.execute(
            "INSERT INTO projects (id, name, description, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            ("proj-001", "AGENTFORGE", "Multi-Agent Software Delivery System — autonomous multi-agent build playbook", "active", now, now),
        )
    db.commit()
    db.close()

    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True, threaded=True)
