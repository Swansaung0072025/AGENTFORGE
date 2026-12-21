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

    # Daily patch plan table - daily patch plans
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patch_plans (
            id TEXT PRIMARY KEY,
            plan_date TEXT NOT NULL UNIQUE,
            plan_data TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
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
    missing = [f for f in fields if not data.get(f)]
    if missing:
        return {"error": "missing required fields", "fields": missing}, 400
    return None, None


VALID_STATUS = {"deployed", "running", "stopped", "failed", "active", "inactive"}
VALID_SEVERITY = {"critical", "high", "medium", "low"}
VALID_EXPOSURE_STATUS = {"exposed", "patched", "mitigated", "ignored"}


# ── Routes ──
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "service": "agentforge", "timestamp": now_iso()})


# ── Deployments ──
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
    err, code = require_fields(data, ["name", "version", "component", "environment"])
    if err:
        return jsonify(err), code
    pid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO deployments
           (id, name, version, component, environment, status, deployed_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (pid, data.get("name"), data.get("version"), data.get("component"),
         data.get("environment"), data.get("status", "deployed"), now, now),
    )
    db.commit()
    row = db.execute("SELECT * FROM deployments WHERE id = ?", (pid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Releases ──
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


# ── Advisories ──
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
    aid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO advisories
           (id, advisory_id, title, description, severity, component, affected_version, fixed_version, published_at, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (aid, data.get("advisory_id"), data.get("title"), data.get("description", ""),
         data.get("severity"), data.get("component"), data.get("affected_version"),
         data.get("fixed_version"), now, now),
    )
    db.commit()
    row = db.execute("SELECT * FROM advisories WHERE id = ?", (aid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Scans ──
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


# ── Exposures ──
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


# ── Patch Plans ──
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
    pid = generate_id()
    now = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO patch_plans
           (id, plan_date, plan_data, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?)""",
        (pid, data.get("plan_date"), json.dumps(data.get("plan_data")), now, now),
    )
    db.commit()
    row = db.execute("SELECT * FROM patch_plans WHERE id = ?", (pid,)).fetchone()
    db.close()
    return jsonify(dict(row)), 201


# ── Stats ──
@app.route("/api/stats", methods=["GET"])
def stats():
    db = get_db()
    stats = {}
    stats["deployment_count"] = db.execute("SELECT COUNT(*) FROM deployments").fetchone()[0]
    stats["release_count"] = db.execute("SELECT COUNT(*) FROM releases").fetchone()[0]
    stats["advisory_count"] = db.execute("SELECT COUNT(*) FROM advisories").fetchone()[0]
    stats["scan_count"] = db.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
    stats["exposure_count"] = db.execute("SELECT COUNT(*) FROM exposures").fetchone()[0]
    stats["exposed_count"] = db.execute("SELECT COUNT(*) FROM exposures WHERE status = 'exposed'").fetchone()[0]
    stats["patched_count"] = db.execute("SELECT COUNT(*) FROM exposures WHERE status = 'patched'").fetchone()[0]
    stats["plan_count"] = db.execute("SELECT COUNT(*) FROM patch_plans").fetchone()[0]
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