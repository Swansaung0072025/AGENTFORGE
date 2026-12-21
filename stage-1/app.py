"""AGENTFORGE — Multi-Agent Software Delivery System
Flask backend with REST API and SQLite database for Exposure challenge.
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

    # Exposure tables
    # Deployments table - software deployments
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS deployments (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            version TEXT NOT NULL,
            component TEXT NOT NULL,
            environment TEXT NOT NULL,
            status TEXT DEFAULT 'deployed',
            deployed_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # Releases table - software releases
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS releases (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            version TEXT NOT NULL,
            component TEXT NOT NULL,
            status TEXT DEFAULT 'released',
            released_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # Advisories table - security advisories
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS advisories (
            id TEXT PRIMARY KEY,
            advisory_id TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            description TEXT,
            severity TEXT NOT NULL,
            component TEXT NOT NULL,
            affected_version TEXT NOT NULL,
            fixed_version TEXT,
            published_at TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Scans table - vulnerability scans
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id TEXT PRIMARY KEY,
            scan_id TEXT NOT NULL UNIQUE,
            component TEXT NOT NULL,
            target_version TEXT NOT NULL,
            status TEXT DEFAULT 'completed',
            scan_type TEXT DEFAULT 'vulnerability',
            executed_at TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Exposures table - which software is exposed to which advisory
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exposures (
            id TEXT PRIMARY KEY,
            advisory_id TEXT NOT NULL,
            deployment_id TEXT NOT NULL,
            component TEXT NOT NULL,
            version TEXT NOT NULL,
            environment TEXT NOT NULL,
            status TEXT DEFAULT 'exposed',
            discovered_at TEXT NOT NULL,
            fixed_by TEXT,
            fix_by_date TEXT,
            FOREIGN KEY (advisory_id) REFERENCES advisories(id),
            FOREIGN KEY (deployment_id) REFERENCES deployments(id)
        )
    """)

    # Patch Plans table - daily patch plan
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patch_plans (
            id TEXT PRIMARY KEY,
            plan_date TEXT NOT NULL UNIQUE,
            plan_data TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # Legacy tables for backward compatibility with existing tests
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


VALID_STATUS = {"deployed", "running", "stopped", "failed", "active", "inactive", "todo", "in_progress", "done"}
VALID_SEVERITY = {"critical", "high", "medium", "low"}
VALID_EXPOSURE_STATUS = {"exposed", "patched", "mitigated", "ignored"}
VALID_TEST_STATUS = {"passed", "failed"}


def validate_task(data):
    err, code = require_fields(data, ["title"])
    if err:
        return err, code
    status = data.get("status", "todo")
    if status not in VALID_STATUS:
        return {"error": "invalid status", "allowed": sorted(VALID_STATUS)}, 400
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
    if data["severity"] not in VALID_SEVERITY:
        return {"error": "invalid severity", "allowed": sorted(VALID_SEVERITY)}, 400
    return None, None


def validate_build(data):
    err, code = require_fields(data, ["version"])
    if err:
        return err, code
    status = data.get("status", "success")
    if status not in VALID_TEST_STATUS:
        return {"error": "invalid status", "allowed": sorted(VALID_TEST_STATUS)}, 400
    return None, None


# ── Routes ──
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "service": "agentforge", "timestamp": now_iso()})


# ── Legacy Projects (compatibility) ──
@app.route("/api/projects", methods=["GET"])
def list_projects():
    db = get_db()
    rows = db.execute("SELECT * FROM deployments ORDER BY deployed_at DESC").fetchall()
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
        """INSERT INTO deployments
           (id, name, version, component, environment, status, deployed_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (pid,
         data.get("name", "AGENTFORGE"),
         data.get("version", "1.0.0"),
         data.get("component", "web-app"),
         data.get("environment", "production"),
         data.get("status", "deployed"),
         now,
         now),
    )
    db.commit()
    row = db.execute("SELECT * FROM deployments WHERE id = ?", (pid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Legacy Agents ──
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
        """INSERT INTO agents
           (id, name, handle, role, description, status, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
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


# ── Legacy Tasks ──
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
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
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


# ── Legacy Test Results ──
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


# ── Legacy Review Findings ──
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


# ── Legacy Build Records ──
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


# ── Exposure Backend Routes ──
@app.route("/api/deployments", methods=["GET"])
def list_deployments():
    db = get_db()
    rows = db.execute("SELECT * FROM deployments ORDER BY deployed_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/deployments", methods=["POST"])
def create_deployment():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    pid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO deployments
           (id, name, version, component, environment, status, deployed_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (pid,
         data.get("name", "AGENTFORGE"),
         data.get("version", "1.0.0"),
         data.get("component", "web-app"),
         data.get("environment", "production"),
         data.get("status", "deployed"),
         now,
         now),
    )
    db.commit()
    row = db.execute("SELECT * FROM deployments WHERE id = ?", (pid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


@app.route("/api/releases", methods=["GET"])
def list_releases():
    db = get_db()
    rows = db.execute("SELECT * FROM releases ORDER BY released_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/releases", methods=["POST"])
def create_release():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = require_fields(data, ["name", "version", "component"])
    if err:
        return jsonify(err), code
    rid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO releases
           (id, name, version, component, status, released_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (rid, data.get("name"), data.get("version"), data.get("component"),
         data.get("status", "released"), now, now),
    )
    db.commit()
    row = db.execute("SELECT * FROM releases WHERE id = ?", (rid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


@app.route("/api/advisories", methods=["GET"])
def list_advisories():
    db = get_db()
    rows = db.execute("SELECT * FROM advisories ORDER BY published_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/advisories", methods=["POST"])
def create_advisory():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = require_fields(data, ["advisory_id", "title", "component", "affected_version", "severity"])
    if err:
        return jsonify(err), code
    rid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO advisories
           (id, advisory_id, title, description, severity, component, affected_version, fixed_version, published_at, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (rid, data.get("advisory_id"), data.get("title"), data.get("description", ""),
         data.get("severity"), data.get("component"), data.get("affected_version"),
         data.get("fixed_version"), now, now),
    )
    db.commit()
    row = db.execute("SELECT * FROM advisories WHERE id = ?", (rid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


@app.route("/api/scans", methods=["GET"])
def list_scans():
    db = get_db()
    rows = db.execute("SELECT * FROM scans ORDER BY executed_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/scans", methods=["POST"])
def create_scan():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = require_fields(data, ["scan_id", "component", "target_version"])
    if err:
        return jsonify(err), code
    sid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO scans
           (id, scan_id, component, target_version, status, scan_type, executed_at, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (sid, data.get("scan_id"), data.get("component"), data.get("target_version"),
         data.get("status", "completed"), data.get("scan_type", "vulnerability"), now, now),
    )
    db.commit()
    row = db.execute("SELECT * FROM scans WHERE id = ?", (sid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


@app.route("/api/exposures", methods=["GET"])
def list_exposures():
    db = get_db()
    rows = db.execute("SELECT * FROM exposures ORDER BY discovered_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/exposures", methods=["POST"])
def create_exposure():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = require_fields(data, ["advisory_id", "deployment_id", "component", "version", "environment"])
    if err:
        return jsonify(err), code
    eid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO exposures
           (id, advisory_id, deployment_id, component, version, environment, status, discovered_at, fixed_by, fix_by_date)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (eid, data.get("advisory_id"), data.get("deployment_id"), data.get("component"),
         data.get("version"), data.get("environment"), data.get("status", "exposed"), now,
         data.get("fixed_by"), data.get("fix_by_date")),
    )
    db.commit()
    row = db.execute("SELECT * FROM exposures WHERE id = ?", (eid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


@app.route("/api/patch-plans", methods=["GET"])
def list_patch_plans():
    db = get_db()
    rows = db.execute("SELECT * FROM patch_plans ORDER BY plan_date DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/patch-plans", methods=["POST"])
def create_patch_plan():
    data = request.get_json()
    if not data:
        return jsonify({"error": "invalid JSON"}), 400
    err, code = require_fields(data, ["plan_date", "plan_data"])
    if err:
        return jsonify(err), code
    bid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO patch_plans
           (id, plan_date, plan_data, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?)""",
        (bid, data.get("plan_date"), json.dumps(data.get("plan_data")), now, now),
    )
    db.commit()
    row = db.execute("SELECT * FROM patch_plans WHERE id = ?", (bid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Dashboard stats ──
@app.route("/api/stats", methods=["GET"])
def stats():
    db = get_db()
    stats = {}
    stats["project_count"] = db.execute("SELECT COUNT(*) FROM deployments").fetchone()[0]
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
    if db.execute("SELECT COUNT(*) FROM deployments").fetchone()[0] == 0:
        now = now_iso()
        deployments = [
            ("dep-001", "web-app", "1.0.0", "web-app", "production", "deployed", now, now),
            ("dep-002", "api-service", "2.1.0", "api-service", "production", "deployed", now, now),
            ("dep-003", "auth-service", "1.5.0", "auth-service", "staging", "deployed", now, now),
        ]
        db.executemany(
            "INSERT INTO deployments (id, name, version, component, environment, status, deployed_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            deployments,
        )
    if db.execute("SELECT COUNT(*) FROM releases").fetchone()[0] == 0:
        now = now_iso()
        releases = [
            ("rel-001", "web-app", "1.0.0", "web-app", "released", now, now),
            ("rel-002", "api-service", "2.1.0", "api-service", "released", now, now),
            ("rel-003", "auth-service", "1.5.0", "auth-service", "released", now, now),
        ]
        db.executemany(
            "INSERT INTO releases (id, name, version, component, status, released_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            releases,
        )
    if db.execute("SELECT COUNT(*) FROM advisories").fetchone()[0] == 0:
        now = now_iso()
        advisories = [
            ("adv-001", "CVE-2024-0001", "Remote Code Execution in web-app", "Critical RCE vulnerability in web-app authentication", "critical", "web-app", "1.0.0", "1.0.1", now, now),
            ("adv-002", "CVE-2024-0002", "SQL Injection in api-service", "SQL injection vulnerability in api-service user lookup", "high", "api-service", "2.1.0", "2.1.1", now, now),
            ("adv-003", "CVE-2024-0003", "Information Disclosure in auth-service", "Sensitive data exposed in auth-service logs", "medium", "auth-service", "1.5.0", "1.5.1", now, now),
        ]
        db.executemany(
            "INSERT INTO advisories (id, advisory_id, title, description, severity, component, affected_version, fixed_version, published_at, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            advisories,
        )
    db.commit()
    db.close()

    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True, threaded=True)