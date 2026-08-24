import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '';

const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor to parse API errors
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    let message = 'Request failed';
    let data = null;
    let status = null;

    if (error.response) {
      status = error.response.status;
      data = error.response.data;
      message = data?.detail || `Request failed: ${status}`;
    } else if (error.request) {
      message = 'Network error: No response received';
    } else {
      message = error.message;
    }

    const customError = new Error(message);
    customError.status = status;
    customError.data = data;
    return Promise.reject(customError);
  }
);

const getAuthHeaders = (token) => (token ? { Authorization: `Bearer ${token}` } : {});

// ── Questions ──────────────────────────────────────────────────────

export async function askQuestion(question, sessionId) {
  return apiClient.post('/ask', { question, session_id: sessionId });
}

// ── Conversations ──────────────────────────────────────────────────

export async function getConversation(sessionId) {
  return apiClient.get(`/conversations/${sessionId}`);
}

// ── Feedback ───────────────────────────────────────────────────────

export async function submitFeedback(messageId, helpful) {
  return apiClient.post('/feedback', { message_id: messageId, helpful });
}

// ── Policy ─────────────────────────────────────────────────────────

export async function uploadPolicy(file, versionLabel, effectiveDate, token) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('version_label', versionLabel);
  if (effectiveDate) {
    formData.append('effective_date', effectiveDate);
  }

  return apiClient.post('/policy/upload', formData, {
    headers: {
      ...getAuthHeaders(token),
      'Content-Type': 'multipart/form-data',
    },
  });
}

export async function getVersions() {
  return apiClient.get('/policy/versions');
}

export async function activateVersion(versionId, token) {
  return apiClient.post(`/policy/versions/${versionId}/activate`, null, {
    headers: getAuthHeaders(token),
  });
}

// ── Admin ──────────────────────────────────────────────────────────

export async function adminLogin(username, password) {
  return apiClient.post('/admin/login', { username, password });
}

export async function getUnanswered(token, resolved = false) {
  return apiClient.get(`/admin/unanswered?resolved=${resolved}`, {
    headers: getAuthHeaders(token),
  });
}

export async function resolveQuestion(questionId, token) {
  return apiClient.post(`/admin/unanswered/${questionId}/resolve`, null, {
    headers: getAuthHeaders(token),
  });
}

export async function getStats(token, days = 30) {
  return apiClient.get(`/admin/stats?days=${days}`, {
    headers: getAuthHeaders(token),
  });
}

// ── Health ──────────────────────────────────────────────────────────

export async function healthCheck() {
  return apiClient.get('/health');
}
