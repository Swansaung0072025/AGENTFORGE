// AGENTFORGE — Cloudflare Worker Backend (Full Stack)
// Simplified, robust implementation

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json",
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, POST, PATCH, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type, Authorization",
    },
  });
}

function errorResponse(message, status = 400, fields = null) {
  const body = { error: message };
  if (fields) body.fields = fields;
  return jsonResponse(body, status);
}

function generateId() {
  return crypto.randomUUID();
}

function nowIso() {
  return new Date().toISOString();
}

function requireFields(data, fields) {
  if (!data) return fields;
  const missing = fields.filter((f) => !data[f]);
  return missing.length ? missing : null;
}

// Get all keys with a prefix from KV
async function listKeysByPrefix(kv, prefix) {
  const results = [];
  let cursor = null;
  do {
    const list = await kv.list({ prefix, cursor, limit: 1000 });
    for (const key of list.keys) {
      results.push(key.name);
    }
    cursor = list.cursor;
  } while (cursor);
  return results;
}

// Get all values for keys with a prefix
async function getAllByPrefix(kv, prefix) {
  const keyNames = await listKeysByPrefix(kv, prefix);
  const results = [];
  for (const keyName of keyNames) {
    const val = await kv.get(keyName, "json");
    if (val) results.push(val);
  }
  results.sort((a, b) => {
    const da = a.created_at || a.deployed_at || a.released_at || a.published_at || a.executed_at || a.discovered_at || a.plan_date || "";
    const db = b.created_at || b.deployed_at || b.released_at || b.published_at || b.executed_at || b.discovered_at || b.plan_date || "";
    return db.localeCompare(da);
  });
  return results;
}

// Seed initial data
async function seedData(kv) {
  const done = await kv.get("seed_done", "json");
  if (done) return;

  const now = nowIso();

  const deployments = [
    { id: "dep-001", name: "web-app", version: "1.0.0", component: "web-app", environment: "production", status: "deployed", deployed_at: now, updated_at: now },
    { id: "dep-002", name: "api-service", version: "2.1.0", component: "api-service", environment: "production", status: "deployed", deployed_at: now, updated_at: now },
    { id: "dep-003", name: "auth-service", version: "1.5.0", component: "auth-service", environment: "staging", status: "deployed", deployed_at: now, updated_at: now },
  ];
  for (const d of deployments) await kv.put(`deployment:${d.id}`, JSON.stringify(d));

  const releases = [
    { id: "rel-001", name: "web-app", version: "1.0.0", component: "web-app", status: "released", released_at: now, updated_at: now },
    { id: "rel-002", name: "api-service", version: "2.1.0", component: "api-service", status: "released", released_at: now, updated_at: now },
    { id: "rel-003", name: "auth-service", version: "1.5.0", component: "auth-service", status: "released", released_at: now, updated_at: now },
  ];
  for (const r of releases) await kv.put(`release:${r.id}`, JSON.stringify(r));

  const advisories = [
    { id: "adv-001", advisory_id: "CVE-2024-0001", title: "Remote Code Execution in web-app", description: "Critical RCE vulnerability", severity: "critical", component: "web-app", affected_version: "1.0.0", fixed_version: "1.0.1", published_at: now, created_at: now },
    { id: "adv-002", advisory_id: "CVE-2024-0002", title: "SQL Injection in api-service", description: "SQL injection vulnerability", severity: "high", component: "api-service", affected_version: "2.1.0", fixed_version: "2.1.1", published_at: now, created_at: now },
    { id: "adv-003", advisory_id: "CVE-2024-0003", title: "Information Disclosure in auth-service", description: "Sensitive data exposed in logs", severity: "medium", component: "auth-service", affected_version: "1.5.0", fixed_version: "1.5.1", published_at: now, created_at: now },
  ];
  for (const a of advisories) await kv.put(`advisory:${a.id}`, JSON.stringify(a));

  const agents = [
    { id: "arch-001", name: "Architect", handle: "@architect", role: "Chief Architect / Orchestrator", description: "Owns the entire delivery process.", status: "connected", created_at: now },
    { id: "dev-001", name: "Developer", handle: "@developer", role: "Senior Software Engineer / Implementer", description: "Builds the actual application.", status: "connected", created_at: now },
    { id: "qa-001", name: "Test Engineer", handle: "@tester", role: "Test Engineer / Automation Specialist", description: "Proves the application works.", status: "connected", created_at: now },
    { id: "rev-001", name: "Reviewer", handle: "@reviewer", role: "Independent Reviewer / Security Engineer", description: "Challenges the work.", status: "connected", created_at: now },
  ];
  for (const a of agents) await kv.put(`agent:${a.id}`, JSON.stringify(a));

  await kv.put("seed_done", JSON.stringify(true));
}

async function handleApi(request, url, env) {
  const path = url.pathname;
  const method = request.method;

  if (method === "OPTIONS") {
    return new Response(null, {
      status: 204,
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, POST, PATCH, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, Authorization",
      },
    });
  }

  await seedData(env.AGENTFORGE_KV);

  const kv = env.AGENTFORGE_KV;

  try {
    // ── Health ──
    if (path === "/api/health" && method === "GET") {
      return jsonResponse({ status: "healthy", service: "agentforge", timestamp: nowIso() });
    }

    // ── Stats ──
    if (path === "/api/stats" && method === "GET") {
      const deployments = await getAllByPrefix(kv, "deployment:");
      const agents = await getAllByPrefix(kv, "agent:");
      const tasks = await getAllByPrefix(kv, "task:");
      const tests = await getAllByPrefix(kv, "test:");
      const reviews = await getAllByPrefix(kv, "review:");

      return jsonResponse({
        project_count: deployments.length,
        agent_count: agents.length,
        task_count: tasks.length,
        task_todo: tasks.filter((t) => t.status === "todo").length,
        task_in_progress: tasks.filter((t) => t.status === "in_progress").length,
        task_done: tasks.filter((t) => t.status === "done").length,
        test_passed: tests.filter((t) => t.status === "passed").length,
        test_failed: tests.filter((t) => t.status === "failed").length,
        review_open: reviews.filter((r) => r.status === "open").length,
        review_closed: reviews.filter((r) => r.status === "closed").length,
      });
    }

    // ── Generic CRUD handler factory ──
    const collection = path.split("/api/")[1]?.split("/")[0];
    const idMatch = path.match(/^\/api\/([^/]+)\/([^/]+)$/);
    const itemId = idMatch ? idMatch[2] : null;

    // Map URL collection names to KV key prefixes
    const prefixMap = {
      deployments: "deployment",
      releases: "release",
      advisories: "advisory",
      scans: "scan",
      exposures: "exposure",
      "patch-plans": "patchplan",
      agents: "agent",
      tasks: "task",
      tests: "test",
      reviews: "review",
      projects: "deployment",
    };
    const kvPrefix = prefixMap[collection] || collection;

    // GET list
    if (method === "GET" && !itemId && collection) {
      const items = await getAllByPrefix(kv, `${kvPrefix}:`);
      return jsonResponse(items);
    }

    // GET single item
    if (method === "GET" && itemId && collection) {
      const val = await kv.get(`${kvPrefix}:${itemId}`, "json");
      if (!val) return errorResponse("not found", 404);
      return jsonResponse(val);
    }

    // POST create
    if (method === "POST" && !itemId && collection) {
      const data = await request.json();
      let required = [];
      switch (collection) {
        case "agents": required = ["name", "handle", "role"]; break;
        case "tasks": required = ["title"]; break;
        case "tests": required = ["test_suite", "test_name", "status"]; break;
        case "reviews": required = ["severity", "component", "title"]; break;
        case "builds": required = ["version"]; break;
        case "deployments": required = ["name", "version", "component", "environment"]; break;
        case "releases": required = ["name", "version", "component"]; break;
        case "advisories": required = ["advisory_id", "title", "component", "affected_version", "severity"]; break;
        case "scans": required = ["scan_id", "component", "target_version"]; break;
        case "exposures": required = ["advisory_id", "deployment_id", "component", "version", "environment"]; break;
        case "patch-plans": required = ["plan_date", "plan_data"]; break;
        case "projects": required = ["name"]; break;
      }
      const missing = requireFields(data, required);
      if (missing) return errorResponse("missing required fields", 400, missing);

      const id = generateId();
      const now = nowIso();
      const item = { id, ...data, created_at: now };
      if (collection === "deployments" || collection === "projects" || collection === "releases" || collection === "patch-plans") {
        item.updated_at = now;
      }
      await kv.put(`${kvPrefix}:${id}`, JSON.stringify(item));
      return jsonResponse(item, 201);
    }

    // PATCH update
    if (method === "PATCH" && itemId && collection) {
      const existing = await kv.get(`${kvPrefix}:${itemId}`, "json");
      if (!existing) return errorResponse("not found", 404);
      const data = await request.json();
      const updated = { ...existing, ...data, updated_at: nowIso() };
      await kv.put(`${kvPrefix}:${itemId}`, JSON.stringify(updated));
      return jsonResponse(updated);
    }

    return errorResponse("not found", 404);
  } catch (err) {
    console.error("Worker error:", err.message);
    return errorResponse("internal server error", 500);
  }
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (url.pathname.startsWith("/api/")) {
      return handleApi(request, url, env);
    }

    try {
      return await env.ASSETS.fetch(request);
    } catch (e) {
      const index = await env.ASSETS.fetch(new URL("/index.html", request.url));
      return index;
    }
  },
};