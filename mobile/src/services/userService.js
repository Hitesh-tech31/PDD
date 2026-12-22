import api from './api';

export const userService = {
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
};
