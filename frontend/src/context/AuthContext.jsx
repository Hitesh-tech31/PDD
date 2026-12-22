import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { authService } from '../services/authService';
import { clearSession, getStoredTokens, getStoredUser, storeSession } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => getStoredUser());
  const [loading, setLoading] = useState(() => Boolean(getStoredTokens().accessToken));

  const syncMe = useCallback(async () => {
    const { accessToken } = getStoredTokens();
    if (!accessToken) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const profile = await authService.me();
      setUser(profile);
      storeSession({ user: profile });
    } catch {
      clearSession();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    syncMe();
  }, [syncMe]);

  useEffect(() => {
    const handleExpired = () => {
      clearSession();
      setUser(null);
    };
    window.addEventListener('rechargeme:auth-expired', handleExpired);
    return () => window.removeEventListener('rechargeme:auth-expired', handleExpired);
  }, []);

  const login = useCallback(async (email, password) => {
    const data = await authService.login({ email, password });
    storeSession(data);
    setUser(data.user);
    return data.user;
  }, []);

  const register = useCallback(async (payload) => {
    const data = await authService.register(payload);
    storeSession(data);
    setUser(data.user);
    return data.user;
  }, []);

  const logout = useCallback(async () => {
    const { refreshToken } = getStoredTokens();
    try {
      if (refreshToken) await authService.logout(refreshToken);
    } catch {
      // Ignore network errors during logout cleanup
    } finally {
      clearSession();
      setUser(null);
    }
  }, []);

  const updateUser = useCallback((updatedUser) => {
    setUser(updatedUser);
    storeSession({ user: updatedUser });
  }, []);

  return (
    <AuthContext.Provider
      value={{ user, loading, isAuthenticated: Boolean(user), login, register, logout, refreshUser: syncMe, updateUser }}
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
