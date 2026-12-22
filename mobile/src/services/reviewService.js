import api from './api';

export const reviewService = {
  async create(payload) {
    const { data } = await api.post('/reviews/', payload);
    return data;
  },
  async getForUser(userId) {
    const { data } = await api.get(`/reviews/user/${userId}`);
    return data;
  },
};
