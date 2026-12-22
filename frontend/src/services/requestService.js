import api from './api';

export const requestService = {
  async create(payload) {
    const { data } = await api.post('/requests/', payload);
    return data;
  },
  async listIncoming(status = 'all') {
    const { data } = await api.get('/requests/incoming', { params: { status } });
    return data;
  },
  async listOutgoing(status = 'all') {
    const { data } = await api.get('/requests/outgoing', { params: { status } });
    return data;
  },
  async getById(id) {
    const { data } = await api.get(`/requests/${id}`);
    return data;
  },
  async approve(id) {
    const { data } = await api.patch(`/requests/${id}/approve`);
    return data;
  },
  async decline(id) {
    const { data } = await api.patch(`/requests/${id}/decline`);
    return data;
  },
  async cancel(id) {
    const { data } = await api.patch(`/requests/${id}/cancel`);
    return data;
  },
  async verifyPickup(id, pin) {
    const { data } = await api.post(`/requests/${id}/verify-pickup`, { pin });
    return data;
  },
  async verifyReturn(id, pin) {
    const { data } = await api.post(`/requests/${id}/verify-return`, { pin });
    return data;
  },
};
