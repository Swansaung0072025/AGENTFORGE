// AGENTFORGE Frontend Application Logic
// Dashboard application logic for the multi-agent software delivery system

// Configuration: API base URL can be set via environment variable
// For local development: leave empty (relative URLs)
// For production: set VITE_API_BASE_URL to your backend URL
// Example: https://agentforge-api.railway.app
const API_BASE = (typeof VITE_API_BASE_URL !== 'undefined') ? VITE_API_BASE_URL : "";

// Helper to make API requests
async function apiRequest(endpoint, options = {}) {
  const url = `${API_BASE}/api${endpoint}`;
  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    },
    ...options
  };

  try {
    const response = await fetch(url, config);

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    if (response.status === 204 || response.headers.get('content-length') === '0') {
      return { success: true };
    }

    return await response.json();
  } catch (error) {
    console.error(`API Error (${endpoint}):`, error);
    throw error;
  }
}

// API Methods
const api = {
  // Health
  health: () => apiRequest('/health'),

  // Stats
  stats: () => apiRequest('/stats'),

  // Projects
  getProjects: () => apiRequest('/projects'),
  createProject: (data) => apiRequest('/projects', {
    method: 'POST',
    body: JSON.stringify(data)
  }),

  // Agents
  getAgents: () => apiRequest('/agents'),
  createAgent: (data) => apiRequest('/agents', {
    method: 'POST',
    body: JSON.stringify(data)
  }),

  // Tasks
  getTasks: () => apiRequest('/tasks'),
  createTask: (data) => apiRequest('/tasks', {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  updateTask: (id, data) => apiRequest(`/tasks/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data)
  }),

  // Tests
  getTests: () => apiRequest('/tests'),
  createTest: (data) => apiRequest('/tests', {
    method: 'POST',
    body: JSON.stringify(data)
  }),

  // Reviews
  getReviews: () => apiRequest('/reviews'),
  createReview: (data) => apiRequest('/reviews', {
    method: 'POST',
    body: JSON.stringify(data)
  }),

  // Builds
  getBuilds: () => apiRequest('/builds'),
  createBuild: (data) => apiRequest('/builds', {
    method: 'POST',
    body: JSON.stringify(data)
  })
};

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { api, API_BASE };
}