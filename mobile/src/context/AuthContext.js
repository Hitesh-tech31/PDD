import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import {
  clearSession,
  getStoredTokens,
  getStoredUser,
  loadSavedBaseUrl,
  setAuthExpiredListener,
  storeSession,
} from '../services/api';
import { authService } from '../services/authService';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const bootstrap = useCallback(async () => {
    try {
      await loadSavedBaseUrl();
      const [cachedUser, { accessToken }] = await Promise.all([
        getStoredUser(),
        getStoredTokens(),
      ]);
      if (!accessToken) {
        setUser(null);
        return;
      }
      if (cachedUser) setUser(cachedUser);
      const profile = await authService.me();
      setUser(profile);
      await storeSession({ user: profile });
    } catch (err) {
      if (err?.response?.status === 401) {
        await clearSession();
        setUser(null);
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    bootstrap();
    setAuthExpiredListener(() => {
      setUser(null);
    });
    return () => setAuthExpiredListener(null);
  }, [bootstrap]);

  const login = useCallback(async (email, password) => {
    const data = await authService.login({ email, password });
    await storeSession(data);
    setUser(data.user);
    return data.user;
  }, []);

  const register = useCallback(async (payload) => {
    const data = await authService.register(payload);
    await storeSession(data);
    setUser(data.user);
    return data.user;
  }, []);

  const logout = useCallback(async () => {
    const { refreshToken } = await getStoredTokens();
    try {
      if (refreshToken) await authService.logout(refreshToken);
    } catch {
      // ignore network error on sign out
    } finally {
      await clearSession();
      setUser(null);
    }
  }, []);

  const updateUser = useCallback(async (nextUser) => {
    setUser(nextUser);
    await storeSession({ user: nextUser });
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
        updateUser,
        refreshUser: bootstrap,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
