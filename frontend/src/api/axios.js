import axios from 'axios';

export const PLACEHOLDER_BACKEND_URL = 'https://techbazaar-backend.onrender.com/api/';

const normalizeApiBaseUrl = (raw) => {
  const trimmed = (raw || '').trim();
  if (!trimmed) {
    return import.meta.env.PROD ? '/api/' : 'http://127.0.0.1:8000/api/';
  }
  return trimmed.endsWith('/') ? trimmed : `${trimmed}/`;
};

export const API_BASE_URL = normalizeApiBaseUrl(import.meta.env.VITE_API_BASE_URL);
export const BACKEND_ORIGIN = API_BASE_URL.replace(/\/api\/?$/, '');
export const IS_PLACEHOLDER_BACKEND = API_BASE_URL === PLACEHOLDER_BACKEND_URL;

export const toArray = (payload) => {
  if (Array.isArray(payload?.results)) return payload.results;
  if (Array.isArray(payload)) return payload;
  return [];
};

export const FALLBACK_MEDIA_IMAGE =
  'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80';

export const handleImageError = (e) => {
  const img = e?.currentTarget;
  if (!img || img.dataset.fallbackApplied) return;
  img.dataset.fallbackApplied = '1';
  img.src = FALLBACK_MEDIA_IMAGE;
};

export const resolveMediaUrl = (url) => {
  if (!url) return FALLBACK_MEDIA_IMAGE;
  if (url.startsWith('http://') || url.startsWith('https://') || url.startsWith('data:')) {
    return url;
  }
  if (url.startsWith('/media/') || url.startsWith('/static/')) {
    return `${BACKEND_ORIGIN}${url}`;
  }
  if (url.startsWith('media/')) {
    return `${BACKEND_ORIGIN}/${url}`;
  }
  return url;
};

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to attach JWT token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle unauthenticated sessions, HTML fallback errors & token refresh
api.interceptors.response.use(
  (response) => {
    const contentType = response.headers?.['content-type'] || '';
    const reqUrl = response.config?.url || '';
    if (
      contentType.includes('text/html') &&
      typeof response.data === 'string' &&
      !reqUrl.includes('/print/')
    ) {
      return Promise.reject(
        new Error('Backend API returned HTML instead of JSON. Please configure VITE_API_BASE_URL.')
      );
    }
    return response;
  },
  async (error) => {
    const originalRequest = error.config;
    const reqUrl = originalRequest?.url || '';
    const isAuthEndpoint = reqUrl.includes('accounts/login/') || reqUrl.includes('accounts/refresh/');

    if (error.response?.status === 401 && !originalRequest?._retry && !isAuthEndpoint) {
      originalRequest._retry = true;
      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        try {
          const res = await axios.post(`${API_BASE_URL}accounts/refresh/`, {
            refresh: refreshToken,
          });
          if (res.data.access) {
            localStorage.setItem('access_token', res.data.access);
            originalRequest.headers.Authorization = `Bearer ${res.data.access}`;
            return api(originalRequest);
          }
        } catch {
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          localStorage.removeItem('user');
          window.dispatchEvent(new Event('auth:logout'));
        }
      } else {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        window.dispatchEvent(new Event('auth:logout'));
      }
    }
    return Promise.reject(error);
  }
);

export default api;
