import axios from 'axios';

// Use environment variable for API URL, fallback to local proxy
const API_BASE = import.meta.env.VITE_API_URL || '/api/v1';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth
export const register = (data) => api.post('/auth/register', data);
export const login = (data) => api.post('/auth/login', data);
export const getMe = () => api.get('/auth/me');

// URL Analysis
export const analyzeUrl = (url) => api.post('/analyze', { url });
export const analyzeBatch = (urls) => api.post('/analyze/batch', { urls });

// History
export const getHistory = (limit = 50) => api.get(`/history?limit=${limit}`);

// Analytics
export const getAnalytics = () => api.get('/analytics');
export const getGlobalAnalytics = () => api.get('/analytics/global');

// Feedback
export const submitFeedback = (data) => api.post('/feedback', data);

// Export
export const exportCSV = () => api.get('/export/csv', { responseType: 'blob' });

// Model info
export const getModelInfo = () => api.get('/model/info');

export default api;

