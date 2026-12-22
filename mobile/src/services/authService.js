import api from './api';

export const authService = {
  async register(payload) {
    const { data } = await api.post('/auth/register', payload);
    return data;
  },
  async login(payload) {
    const { data } = await api.post('/auth/login', payload);
    return data;
  },
  async logout(refreshToken) {
    const { data } = await api.post('/auth/logout', { refresh_token: refreshToken || null });
    return data;
  },
  async me() {
    const { data } = await api.get('/auth/me');
    return data;
  },
  async forgotPassword(email) {
    const { data } = await api.post('/auth/forgot-password', { email });
    return data;
  },
  async resetPassword(token, newPassword) {
    const { data } = await api.post('/auth/reset-password', {
      token,
      new_password: newPassword,
    });
    return data;
  },
};
