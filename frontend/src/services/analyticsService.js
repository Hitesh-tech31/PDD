import api from './api';

function cleanParams(params) {
  return Object.fromEntries(
    Object.entries(params || {}).filter(([, v]) => v !== undefined && v !== null && v !== '')
  );
}

export const analyticsService = {
  async getDashboardSummary() {
    const { data } = await api.get('/dashboard/summary');
    return data;
  },
  async getActiveSession() {
    const { data } = await api.get('/dashboard/active-session');
    return data.session;
  },
  async getRecentActivity(limit = 8) {
    const { data } = await api.get('/dashboard/recent-activity', { params: { limit } });
    return data;
  },
  async getInsights() {
    const { data } = await api.get('/dashboard/insights');
    return data;
  },
  async getOverview(params) {
    const { data } = await api.get('/analytics/overview', { params: cleanParams(params) });
    return data;
  },
  async getSessions(params) {
    const { data } = await api.get('/analytics/sessions', { params: cleanParams(params) });
    return data;
  },
  async getConnectors(params) {
    const { data } = await api.get('/analytics/connectors', { params: cleanParams(params) });
    return data;
  },
  async getPeakHours(params) {
    const { data } = await api.get('/analytics/peak-hours', { params: cleanParams(params) });
    return data;
  },
  async getImpact(params) {
    const { data } = await api.get('/analytics/impact', { params: cleanParams(params) });
    return data;
  },
};
