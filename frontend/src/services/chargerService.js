import api from './api';

export const chargerService = {
  async listNearby(params) {
    const cleaned = Object.fromEntries(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '')
    );
    const { data } = await api.get('/chargers/nearby', { params: cleaned });
    return data;
  },
  async listMine() {
    const { data } = await api.get('/chargers/mine');
    return data;
  },
  async getById(id) {
    const { data } = await api.get(`/chargers/${id}`);
    return data;
  },
  async create(payload) {
    const { data } = await api.post('/chargers/', payload);
    return data;
  },
  async update(id, payload) {
    const { data } = await api.put(`/chargers/${id}`, payload);
    return data;
  },
  async updateStatus(id, status) {
    const { data } = await api.patch(`/chargers/${id}/status`, { status });
    return data;
  },
  async remove(id) {
    const { data } = await api.delete(`/chargers/${id}`);
    return data;
  },
  async uploadImage(file) {
    const formData = new FormData();
    formData.append('file', file);
    const { data } = await api.post('/chargers/upload-image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return data;
  },
};
