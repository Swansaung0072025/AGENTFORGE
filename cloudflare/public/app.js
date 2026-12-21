// AGENTFORGE Frontend JavaScript — Dashboard application logic
const API_BASE = ""; // Same-origin Flask API

let currentView = "dashboard";

// ── Navigation ──
function navigate(view) {
  currentView = view;
  document.querySelectorAll('[id^="view-"]').forEach(el => el.classList.add("hidden"));
  const target = document.getElementById(`view-${view}`);
  if (target) target.classList.remove("hidden");
  document.querySelectorAll('.sidebar-item').forEach(el => el.classList.remove("active", "text-indigo-600", "font-medium"));
  document.querySelectorAll('.sidebar-item').forEach(el => el.classList.add("text-gray-600"));
  const navBtn = document.getElementById(`nav-${view}`);
  if (navBtn) {
    navBtn.classList.remove("text-gray-600");
    navBtn.classList.add("active", "text-indigo-600", "font-medium");
  }
  const titles = {
    dashboard: ["Dashboard", "Multi-agent software delivery oversight"],
    agents: ["Agents", "Band Desktop agents participating in AGENTFORGE delivery"],
    tasks: ["Task Board", "Project tasks, ownership, and dependencies"],
    tests: ["Test Results", "Unit, integration, and end-to-end test execution"],
    reviews: ["Review Findings", "Independent code review and security audit findings"],
    exposures: ["Exposures", "Security exposure tracking across deployments"],
  };
  const [title, subtitle] = titles[view] || titles.dashboard;
  document.getElementById("page-title").textContent = title;
  document.getElementById("page-subtitle").textContent = subtitle;

  if (view === "dashboard") loadDashboard();
  if (view === "agents") loadAgents();
  if (view === "tasks") loadTasks();
  if (view === "tests") loadTests();
  if (view === "reviews") loadReviews();
  if (view === "exposures") loadExposures();
}

// ── API Helpers ──
async function apiGet(path) {
  const res = await fetch(`${API_BASE}/api${path}`);
  return res.json();
}

async function apiPost(path, body) {
  const res = await fetch(`${API_BASE}/api${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return res.json();
}

// ── Security helper ──
function sanitizeHtml(html) {
  const div = document.createElement("div");
  div.textContent = html;
  return div.innerHTML;
}

// ── Load Dashboard ──
async function loadDashboard() {
  try {
    const [stats, agents, tasks, tests, exposures] = await Promise.all([
      apiGet("/stats"),
      apiGet("/agents"),
      apiGet("/tasks"),
      apiGet("/tests"),
      apiGet("/exposures"),
    ]);

    document.getElementById("stat-projects").textContent = stats.deployment_count || 0;
    document.getElementById("stat-agents").textContent = stats.agent_count || 0;
    document.getElementById("stat-tasks").textContent = stats.task_count || 0;
    document.getElementById("stat-tests").textContent = stats.test_passed || 0;

    // Agents overview
    const agentsOverview = document.getElementById("agents-overview");
    agentsOverview.innerHTML = agents.map(a => `
      <div class="task-card p-4 flex items-center gap-4">
        <div class="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600 font-bold">${a.handle.charAt(1).toUpperCase()}</div>
        <div class="flex-1">
          <div class="flex justify-between items-baseline">
            <span class="font-semibold text-gray-900">${sanitizeHtml(a.name)}</span>
            <span class="text-xs font-bold text-gray-400 uppercase tracking-wider">${a.role.split(" / ")[0]}</span>
          </div>
          <div class="text-xs text-gray-500">${a.handle}</div>
        </div>
        <span class="status-badge status-connected">Connected</span>
      </div>
    `).join("");

    // Tasks preview (last 6)
    const tasksPreview = document.getElementById("tasks-preview");
    const recentTasks = tasks.slice(0, 6);
    if (recentTasks.length === 0) {
      tasksPreview.innerHTML = '<p class="text-gray-500 text-sm">No tasks yet.</p>';
    } else {
      tasksPreview.innerHTML = recentTasks.map(t => `
        <div class="flex items-center justify-between py-3 border-b border-gray-50 last:border-0">
          <div>
            <div class="text-sm font-medium text-gray-900 truncate max-w-[200px]">${sanitizeHtml(t.title)}</div>
            <div class="text-xs text-gray-500">${t.assignee_handle || "Unassigned"}</div>
          </div>
          <span class="status-badge status-${t.status}">${t.status}</span>
        </div>
      `).join("");
    }

    // Exposures preview
    const exposuresPreview = document.getElementById("exposures-preview");
    if (exposures.length === 0) {
      exposuresPreview.innerHTML = '<p class="text-gray-500 text-sm">No exposures yet.</p>';
    } else {
      exposuresPreview.innerHTML = exposures.map(e => `
        <div class="task-card p-4 flex items-center justify-between">
          <div class="flex-1">
            <div class="text-sm font-medium text-gray-900">${sanitizeHtml(e.component)} — ${sanitizeHtml(e.version)}</div>
            <div class="text-xs text-gray-500">${e.environment}</div>
            <div class="text-xs text-gray-500">${sanitizeHtml(e.status)}</div>
          </div>
          <div class="text-right text-xs text-gray-500">${sanitizeHtml(e.advisory_id || "N/A")}</div>
        </div>
      `).join("");
    }

    // Tests preview
    const testsPreview = document.getElementById("tests-preview");
    if (tests.length === 0) {
      testsPreview.innerHTML = '<p class="text-gray-500 text-sm">No test results yet.</p>';
    } else {
      const passed = tests.filter(t => t.status === "passed").length;
      const failed = tests.filter(t => t.status === "failed").length;
      testsPreview.innerHTML = `
        <div class="space-y-3">
          <div class="flex items-center justify-between text-sm">
            <span class="text-gray-600">Tests Passed</span>
            <span class="font-medium text-gray-900">${passed}</span>
          </div>
          <div class="flex items-center justify-between text-sm">
            <span class="text-gray-600">Tests Failed</span>
            <span class="font-medium text-gray-900">${failed}</span>
          </div>
          <div class="w-full bg-gray-200 rounded-full h-2 mt-3">
            <div class="bg-green-500 h-2 rounded-full" style="width: ${tests.length > 0 ? Math.round(passed / tests.length * 100) : 0}%"></div>
          </div>
          <p class="text-xs text-gray-500 mt-2">${tests.length} test(s) executed</p>
        </div>
      `;
    }
  } catch (e) {
    console.error("Dashboard load error:", e);
  }
}

// ── Load Agents ──
async function loadAgents() {
  try {
    const agents = await apiGet("/agents");
    const container = document.getElementById("agents-list");
    container.innerHTML = agents.map(a => `
      <div class="task-card p-4 flex items-center justify-between">
        <div class="flex items-center gap-4">
          <div class="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600 font-bold text-lg">${a.handle.charAt(1).toUpperCase()}</div>
          <div>
            <div class="font-semibold text-gray-900">${sanitizeHtml(a.name)}</div>
            <div class="text-sm text-gray-500">${a.handle}</div>
            <div class="text-xs font-medium text-indigo-600 mt-1">${a.role}</div>
          </div>
        </div>
        <div class="text-right">
          <span class="status-badge status-connected">${a.status}</span>
        </div>
      </div>
    `).join("");
  } catch (e) {
    console.error("Agents load error:", e);
  }
}

// ── Load Tasks ──
async function loadTasks() {
  try {
    const tasks = await apiGet("/tasks");
    const agents = await apiGet("/agents");

    // Populate assignee dropdown
    const select = document.getElementById("task-assignee");
    select.innerHTML = '<option value="">Unassigned</option>' + agents.map(a => `<option value="${a.handle}">${sanitizeHtml(a.name)} (${a.handle})</option>`).join("");

    // Render board
    ["todo", "in_progress", "done"].forEach(status => {
      const container = document.getElementById(`board-${status}`);
      container.innerHTML = "";
      const columnTasks = tasks.filter(t => t.status === status);
      columnTasks.forEach(t => {
        const el = document.createElement("div");
        el.className = "task-card p-4 rounded-lg shadow-sm border";
        el.innerHTML = `
          <div class="font-medium text-gray-900 text-sm">${sanitizeHtml(t.title)}</div>
          ${t.description ? `<div class="text-xs text-gray-500 mt-1 line-clamp-2">${sanitizeHtml(t.description)}</div>` : ""}
          <div class="mt-3 flex items-center gap-2">
            ${t.assignee_handle ? `<span class="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded">${sanitizeHtml(t.assignee_handle)}</span>` : `<span class="text-xs text-gray-400">Unassigned</span>`}
            <span class="ml-auto text-xs font-medium text-indigo-600">${t.priority}</span>
          </div>
        `;
        container.appendChild(el);
      });
    });
  } catch (e) {
    console.error("Tasks load error:", e);
  }
}

// ── Load Tests ──
async function loadTests() {
  try {
    const tests = await apiGet("/tests");
    const container = document.getElementById("tests-list");
    if (tests.length === 0) {
      container.innerHTML = '<p class="text-gray-500 text-sm">No test results yet.</p>';
      return;
    }
    container.innerHTML = tests.map(t => `
      <div class="task-card p-4 flex items-center justify-between">
        <div>
          <div class="font-medium text-gray-900 text-sm">${sanitizeHtml(t.test_name)}</div>
          <div class="text-xs text-gray-500 mono">${sanitizeHtml(t.test_suite)}</div>
        </div>
        <div class="text-right">
          <span class="status-badge status-${t.status}">${t.status}</span>
          ${t.duration_ms ? `<div class="text-xs text-gray-500 mt-1">${t.duration_ms}ms</div>` : ""}
        </div>
      </div>
    `).join("");
  } catch (e) {
    console.error("Tests load error:", e);
  }
}

// ── Load Reviews ──
async function loadReviews() {
  try {
    const reviews = await apiGet("/reviews");
    const container = document.getElementById("reviews-list");
    if (reviews.length === 0) {
      container.innerHTML = '<p class="text-gray-500 text-sm">No review findings yet.</p>';
      return;
    }
    container.innerHTML = reviews.map(r => `
      <div class="task-card p-4 border-l-4 ${r.severity === "critical" ? "border-red-500" : r.severity === "high" ? "border-orange-500" : "border-blue-500"}">
        <div class="flex justify-between items-start">
          <div>
            <div class="flex items-center gap-2 mb-1">
              <span class="text-xs font-bold ${r.severity === "critical" ? "text-red-600" : r.severity === "high" ? "text-orange-600" : "text-blue-600"}">${r.severity.toUpperCase()}</span>
              <span class="status-badge status-${r.status} text-xs">${r.status}</span>
            </div>
            <div class="font-medium text-gray-900 text-sm">${sanitizeHtml(r.title)}</div>
            <div class="text-xs text-gray-500 mt-1">${sanitizeHtml(r.component)}</div>
          </div>
        </div>
        ${r.description ? `<p class="text-sm text-gray-700 mt-2">${sanitizeHtml(r.description)}</p>` : ""}
      </div>
    `).join("");
  } catch (e) {
    console.error("Reviews load error:", e);
  }
}

// ── Load Exposures ──
async function loadExposures() {
  try {
    const exposures = await apiGet("/exposures");
    const container = document.getElementById("exposures-list");
    if (exposures.length === 0) {
      container.innerHTML = '<p class="text-gray-500 text-sm">No exposure records yet.</p>';
      return;
    }
    container.innerHTML = exposures.map(e => `
      <div class="task-card p-4 border-l-4 ${e.severity === "critical" ? "border-red-500" : e.severity === "high" ? "border-orange-500" : "border-blue-500"}">
        <div class="flex justify-between items-start">
          <div>
            <div class="flex items-center gap-2 mb-1">
              <span class="text-xs font-bold ${e.severity === "critical" ? "text-red-600" : e.severity === "high" ? "text-orange-600" : "text-blue-600"}">${e.severity.toUpperCase()}</span>
              <span class="status-badge status-${e.status} text-xs">${e.status}</span>
            </div>
            <div class="font-medium text-gray-900 text-sm">${sanitizeHtml(e.component)} ${sanitizeHtml(e.version)}</div>
            <div class="text-xs text-gray-500 mt-1">${sanitizeHtml(e.environment)}</div>
          </div>
        </div>
        <div class="flex justify-between items-start mt-2">
          <div>
            <div class="text-xs text-gray-500 mt-1">Advisory: <span class="font-medium">${sanitizeHtml(e.advisory_id || "N/A")}</span></div>
            <div class="text-xs text-gray-500">Discovered: ${sanitizeHtml(e.discovered_at || "N/A")}</div>
          </div>
          <div class="text-right text-xs text-gray-500">
            ${e.fix_by_date ? `<div>Fix by: ${sanitizeHtml(e.fix_by_date)}</div>` : ""}
            ${e.fixed_by ? `<div>Fixed by: ${sanitizeHtml(e.fixed_by)}</div>` : ""}
          </div>
        </div>
      </div>
    `).join("");
  } catch (e) {
    console.error("Exposures load error:", e);
  }
}

// ── Task Modal ──
function openTaskModal() {
  document.getElementById("task-modal").classList.add("open");
  document.getElementById("task-title").value = "";
  document.getElementById("task-description").value = "";
  document.getElementById("task-assignee").value = "";
}

function closeTaskModal() {
  document.getElementById("task-modal").classList.remove("open");
}

document.getElementById("task-form").onsubmit = async (e) => {
  e.preventDefault();
  const title = document.getElementById("task-title").value;
  const description = document.getElementById("task-description").value;
  const assignee = document.getElementById("task-assignee").value;
  try {
    await apiPost("/tasks", { title, description, assignee_handle: assignee || null, status: "todo" });
    closeTaskModal();
    loadTasks();
    loadDashboard();
  } catch (err) {
    alert("Failed to create task");
  }
};

// ── Initialization ──
document.addEventListener("DOMContentLoaded", () => {
  loadDashboard();
});