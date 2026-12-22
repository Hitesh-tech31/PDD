import axios from 'axios';
import Constants from 'expo-constants';
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

const KEYS = {
  access: 'rechargeme_access_token',
  refresh: 'rechargeme_refresh_token',
  user: 'rechargeme_user',
  apiBaseUrl: 'rechargeme_api_base_url',
  lastLocation: 'rechargeme_last_location',
};

function getDefaultBaseUrl() {
  const envUrl = process.env.EXPO_PUBLIC_API_BASE_URL;
  if (envUrl) return envUrl.replace(/\/+$/, '');
  const extraUrl = Constants.expoConfig?.extra?.apiBaseUrl;
  if (extraUrl) return extraUrl.replace(/\/+$/, '');
  if (Platform.OS === 'android') return 'http://10.0.2.2:8000/api';
  return 'http://localhost:8000/api';
}

let currentBaseUrl = getDefaultBaseUrl();
let authExpiredListener = null;

export function setAuthExpiredListener(fn) {
  authExpiredListener = fn;
}

export function getApiBaseUrl() {
  return currentBaseUrl;
}

export async function loadSavedBaseUrl() {
  try {
    const saved = await SecureStore.getItemAsync(KEYS.apiBaseUrl);
    if (saved && saved.startsWith('http')) {
      currentBaseUrl = saved.replace(/\/+$/, '');
      api.defaults.baseURL = currentBaseUrl;
    }
  } catch {
    // ignore SecureStore unavailable in web preview
  }
  return currentBaseUrl;
}

export async function setApiBaseUrl(url) {
  const cleaned = String(url || '').trim().replace(/\/+$/, '');
  if (!cleaned.startsWith('http://') && !cleaned.startsWith('https://')) {
    throw new Error('URL must start with http:// or https://');
  }
  currentBaseUrl = cleaned;
  api.defaults.baseURL = cleaned;
  await SecureStore.setItemAsync(KEYS.apiBaseUrl, cleaned);
  return cleaned;
}

export async function getStoredTokens() {
  try {
    const [accessToken, refreshToken] = await Promise.all([
      SecureStore.getItemAsync(KEYS.access),
      SecureStore.getItemAsync(KEYS.refresh),
    ]);
    return { accessToken, refreshToken };
  } catch {
    return { accessToken: null, refreshToken: null };
  }
}

export async function storeSession({ access_token, refresh_token, user }) {
  try {
    const ops = [];
    if (access_token) ops.push(SecureStore.setItemAsync(KEYS.access, access_token));
    if (refresh_token) ops.push(SecureStore.setItemAsync(KEYS.refresh, refresh_token));
    if (user) ops.push(SecureStore.setItemAsync(KEYS.user, JSON.stringify(user)));
    await Promise.all(ops);
  } catch {
    // ignore
  }
}

export async function clearSession() {
  try {
    await Promise.all([
      SecureStore.deleteItemAsync(KEYS.access),
      SecureStore.deleteItemAsync(KEYS.refresh),
      SecureStore.deleteItemAsync(KEYS.user),
    ]);
  } catch {
    // ignore
  }
}

export async function getStoredUser() {
  try {
    const raw = await SecureStore.getItemAsync(KEYS.user);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export async function getSavedLocation() {
  try {
    const raw = await SecureStore.getItemAsync(KEYS.lastLocation);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export async function saveLocation(loc) {
  try {
    await SecureStore.setItemAsync(KEYS.lastLocation, JSON.stringify(loc));
  } catch {
    // ignore
  }
}

const api = axios.create({
  baseURL: currentBaseUrl,
  headers: { 'Content-Type': 'application/json' },
  timeout: 15000,
});

api.interceptors.request.use(async (config) => {
  config.baseURL = currentBaseUrl;
  const { accessToken } = await getStoredTokens();
  if (accessToken && !config.headers.Authorization) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }
  return config;
});

let isRefreshing = false;
let failedQueue = [];

function processQueue(error, newAccessToken = null) {
  failedQueue.forEach(({ resolve, reject }) => {
    if (error) reject(error);
    else resolve(newAccessToken);
  });
  failedQueue = [];
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    const status = error.response?.status;
    const isAuthRoute =
      originalRequest?.url?.includes('/auth/login') ||
      originalRequest?.url?.includes('/auth/register') ||
      originalRequest?.url?.includes('/auth/refresh');

    if (status === 401 && !originalRequest?._retry && !isAuthRoute) {
      const { refreshToken } = await getStoredTokens();
      if (!refreshToken) {
        await clearSession();
        authExpiredListener?.();
        return Promise.reject(error);
      }

      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        }).then((token) => {
          originalRequest.headers.Authorization = `Bearer ${token}`;
          return api(originalRequest);
        });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      try {
        const { data } = await axios.post(`${currentBaseUrl}/auth/refresh`, {
          refresh_token: refreshToken,
        });
        await storeSession(data);
        processQueue(null, data.access_token);
        originalRequest.headers.Authorization = `Bearer ${data.access_token}`;
        return api(originalRequest);
      } catch (refreshErr) {
        processQueue(refreshErr, null);
        await clearSession();
        authExpiredListener?.();
        return Promise.reject(refreshErr);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

export default api;
