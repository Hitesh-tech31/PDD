import api from './api';

export const userService = {
  async getProfile() {
    const { data } = await api.get('/users/profile');
    return data;
  },
  async updateProfile(payload) {
    const { data } = await api.put('/users/profile', payload);
    return data;
  },
  async changePassword(currentPassword, newPassword) {
    const { data } = await api.put('/users/change-password', {
      current_password: currentPassword,
      new_password: newPassword,
    });
    return data;
  },
  async deleteAccount() {
    const { data } = await api.delete('/users/account');
    return data;
  },
  async exportData() {
    const { data } = await api.get('/users/export');
    return data;
  },
  async uploadAvatar(file) {
    const formData = new FormData();
    formData.append('file', file);
    const { data } = await api.post('/users/upload-avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return data;
  },
};
