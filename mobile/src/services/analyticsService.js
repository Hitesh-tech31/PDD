import api from './api';

export const analyticsService = {
  async getDashboardSummary() {
    const { data } = await api.get('/dashboard/summary');
    return data;
  },
  async getActiveSession() {
    const { data } = await api.get('/dashboard/active-session');
    return data.session;
  },
  async getRecentActivity(limit = 6) {
    const { data } = await api.get('/dashboard/recent-activity', { params: { limit } });
    return data;
  },
  async getInsights() {
    const { data } = await api.get('/dashboard/insights');
    return data;
  },
  async getOverview(params) {
    const { data } = await api.get('/analytics/overview', { params });
    return data;
  },
  async getConnectors(params) {
    const { data } = await api.get('/analytics/connectors', { params });
    return data;
  },
  async getPeakHours(params) {
    const { data } = await api.get('/analytics/peak-hours', { params });
    return data;
  },
  async getImpact(params) {
    const { data } = await api.get('/analytics/impact', { params });
    return data;
  },
};
