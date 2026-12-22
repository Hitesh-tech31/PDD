import api from './api';

export const geoService = {
  async search(query, limit = 5) {
    const { data } = await api.get('/geo/search', { params: { q: query, limit } });
    return data;
  },
  async reverse(lat, lng) {
    const { data } = await api.get('/geo/reverse', { params: { lat, lng } });
    return data;
  },
  async ipLocate() {
    const { data } = await api.get('/geo/ip-locate');
    return data;
  },
  async route({ fromLat, fromLng, chargerId, toLat, toLng }) {
    const params = { from_lat: fromLat, from_lng: fromLng };
    if (chargerId) params.charger_id = chargerId;
    else {
      params.to_lat = toLat;
      params.to_lng = toLng;
    }
    const { data } = await api.get('/geo/route', { params });
    return data;
  },
};
