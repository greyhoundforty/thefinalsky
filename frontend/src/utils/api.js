const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

class APIError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
    this.name = 'APIError';
  }
}

async function request(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  const token = localStorage.getItem('access_token');
  
  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options.headers,
    },
    ...options,
  };

  const response = await fetch(url, config);
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new APIError(error.detail || 'Request failed', response.status);
  }
  
  return response.json();
}

export const api = {
  // Auth
  async loginAtProto(handle, password) {
    return request('/auth/atproto/login', {
      method: 'POST',
      body: JSON.stringify({ handle, password }),
    });
  },

  async getLastFMAuthUrl() {
    const data = await request('/auth/lastfm/authorize');
    return data.auth_url;
  },

  async connectLastFM(token) {
    return request(`/auth/lastfm/callback?token=${token}`);
  },

  async disconnectLastFM() {
    return request('/auth/lastfm/disconnect', {
      method: 'POST',
    });
  },

  // Profile
  async getProfile() {
    return request('/profile');
  },

  // Scrobbles
  async getScrobbles(limit = 50, page = 1) {
    return request(`/scrobbles?limit=${limit}&page=${page}`);
  },

  async getUserScrobbles(handle, limit = 50) {
    return request(`/users/${handle}/scrobbles?limit=${limit}`);
  },

  // Discovery
  async discoverUsers() {
    return request('/users/discover');
  },
};

export { APIError };
