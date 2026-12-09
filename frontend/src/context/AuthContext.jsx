import React, { createContext, useContext, useState, useEffect } from 'react';
import api from '../api/axios';

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      localStorage.removeItem('user');
      return null;
    }
  });
  const [token, setToken] = useState(() => localStorage.getItem('access_token'));
  const [loading, setLoading] = useState(true);

  const persistSession = (access, refresh, userData) => {
    localStorage.setItem('access_token', access);
    if (refresh) localStorage.setItem('refresh_token', refresh);
    localStorage.setItem('user', JSON.stringify(userData));
    setToken(access);
    setUser(userData);
  };

  const refreshUser = async () => {
    const storedToken = localStorage.getItem('access_token');
    if (!storedToken) return null;
    const res = await api.get('accounts/profile/');
    setUser(res.data);
    localStorage.setItem('user', JSON.stringify(res.data));
    return res.data;
  };

  useEffect(() => {
    const verifyUser = async () => {
      const storedToken = localStorage.getItem('access_token');
      if (storedToken) {
        try {
          const res = await api.get('accounts/profile/');
          setUser(res.data);
          localStorage.setItem('user', JSON.stringify(res.data));
        } catch {
          setUser(null);
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          localStorage.removeItem('user');
        }
      }
      setLoading(false);
    };
    verifyUser();
    const handleForcedLogout = () => {
      setToken(null);
      setUser(null);
    };
    window.addEventListener('auth:logout', handleForcedLogout);
    return () => window.removeEventListener('auth:logout', handleForcedLogout);
  }, []);

  const login = async (username, password) => {
    const res = await api.post('accounts/login/', { username, password });
    const { access, refresh, user: userData, must_change_password } = res.data;
    const enrichedUser = { ...userData, must_change_password: Boolean(must_change_password || userData?.must_change_password) };
    persistSession(access, refresh, enrichedUser);
    return enrichedUser;
  };

  const register = async (formData) => {
    const res = await api.post('accounts/register/', formData);
    const { access, refresh, user: userData } = res.data;
    persistSession(access, refresh, userData);
    return userData;
  };

  const googleLogin = async (credential) => {
    const res = await api.post('accounts/google/', { credential });
    if (res.data.needs_profile_completion) {
      return res.data;
    }
    const { access, refresh, user: userData } = res.data;
    persistSession(access, refresh, userData);
    return res.data;
  };

  const completeGoogleProfile = async (payload) => {
    const res = await api.post('accounts/google/complete/', payload);
    const { access, refresh, user: userData } = res.data;
    persistSession(access, refresh, userData);
    return userData;
  };

  const changePassword = async (currentPassword, newPassword, confirmPassword) => {
    const res = await api.post('accounts/change-password/', {
      current_password: currentPassword,
      new_password: newPassword,
      confirm_password: confirmPassword ?? newPassword,
    });
    if (res.data.reauth_required) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('user');
      setToken(null);
      setUser(null);
    } else if (res.data.user) {
      setUser(res.data.user);
      localStorage.setItem('user', JSON.stringify(res.data.user));
    }
    return res.data;
  };

  const logout = () => {
    const storedToken = localStorage.getItem('access_token');
    if (storedToken) {
      api.post('accounts/logout/').catch(() => {});
    }
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    setToken(null);
    setUser(null);
  };

  const updateProfile = async (profileData) => {
    const res = await api.put('accounts/profile/', profileData);
    setUser(res.data);
    localStorage.setItem('user', JSON.stringify(res.data));
    return res.data;
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: !!user,
        isAdmin: !!user?.is_staff,
        mustChangePassword: !!user?.must_change_password,
        loading,
        login,
        register,
        googleLogin,
        completeGoogleProfile,
        changePassword,
        refreshUser,
        logout,
        updateProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
