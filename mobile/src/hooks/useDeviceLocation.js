import { useCallback, useEffect, useState } from 'react';
import * as Location from 'expo-location';
import { getSavedLocation, saveLocation } from '../services/api';
import { geoService } from '../services/geoService';
import { DEFAULT_MAP_CENTER } from '../utils/constants';

export function useDeviceLocation({ autoDetect = false } = {}) {
  const [coords, setCoords] = useState(DEFAULT_MAP_CENTER);
  const [label, setLabel] = useState('Default Area (Bengaluru)');
  const [source, setSource] = useState('default'); // 'default' | 'gps' | 'network' | 'search' | 'map'
  const [locating, setLocating] = useState(false);
  const [error, setError] = useState(null);

  const commitLocation = useCallback(async (lat, lng, src, knownLabel = null) => {
    const cleanLat = Number(Number(lat).toFixed(6));
    const cleanLng = Number(Number(lng).toFixed(6));
    setCoords({ lat: cleanLat, lng: cleanLng });
    setSource(src);
    setError(null);

    if (knownLabel) {
      setLabel(knownLabel);
      await saveLocation({ lat: cleanLat, lng: cleanLng, label: knownLabel, source: src });
      return knownLabel;
    }

    const fallback = `${cleanLat.toFixed(3)}, ${cleanLng.toFixed(3)}`;
    setLabel(fallback);
    try {
      const rev = await geoService.reverse(cleanLat, cleanLng);
      const nice = rev?.area_label || rev?.label || fallback;
      setLabel(nice);
      await saveLocation({ lat: cleanLat, lng: cleanLng, label: nice, source: src });
      return nice;
    } catch {
      await saveLocation({ lat: cleanLat, lng: cleanLng, label: fallback, source: src });
      return fallback;
    }
  }, []);

  const requestCurrentLocation = useCallback(async () => {
    setLocating(true);
    setError(null);
    try {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status === 'granted') {
        try {
          const pos = await Location.getCurrentPositionAsync({
            accuracy: Location.Accuracy.High,
          });
          await commitLocation(pos.coords.latitude, pos.coords.longitude, 'gps');
          setLocating(false);
          return { ok: true, source: 'gps', lat: pos.coords.latitude, lng: pos.coords.longitude };
        } catch {
          // Stage 2: balanced accuracy (works better indoors / Android emulators)
          const pos = await Location.getCurrentPositionAsync({
            accuracy: Location.Accuracy.Balanced,
          });
          await commitLocation(pos.coords.latitude, pos.coords.longitude, 'gps');
          setLocating(false);
          return { ok: true, source: 'gps', lat: pos.coords.latitude, lng: pos.coords.longitude };
        }
      }

      // Stage 3: Backend IP-approximate fallback
      try {
        const ipRes = await geoService.ipLocate();
        if (ipRes?.lat != null && ipRes?.lng != null) {
          await commitLocation(ipRes.lat, ipRes.lng, 'network', ipRes.area_label || 'Approx. City');
          setError('Location permission denied. Using approximate network city — allow GPS or search your area.');
          setLocating(false);
          return { ok: true, source: 'network', lat: ipRes.lat, lng: ipRes.lng };
        }
      } catch {
        // ignore
      }

      setError('Location permission denied. Allow location access or search your area manually.');
      setLocating(false);
      return { ok: false };
    } catch {
      // Fallback to IP lookup on unexpected GPS error
      try {
        const ipRes = await geoService.ipLocate();
        if (ipRes?.lat != null && ipRes?.lng != null) {
          await commitLocation(ipRes.lat, ipRes.lng, 'network', ipRes.area_label || 'Approx. City');
          setError('GPS unavailable. Using approximate network location.');
          setLocating(false);
          return { ok: true, source: 'network', lat: ipRes.lat, lng: ipRes.lng };
        }
      } catch {
        // ignore
      }
      setError('Could not detect GPS location. Search your area above.');
      setLocating(false);
      return { ok: false };
    }
  }, [commitLocation]);

  const setManualLocation = useCallback(
    async (lat, lng, manualLabel = null, src = 'search') => {
      await commitLocation(lat, lng, src, manualLabel);
    },
    [commitLocation]
  );

  useEffect(() => {
    (async () => {
      const saved = await getSavedLocation();
      if (saved?.lat != null && saved?.lng != null) {
        setCoords({ lat: saved.lat, lng: saved.lng });
        if (saved.label) setLabel(saved.label);
        if (saved.source) setSource(saved.source);
      } else if (autoDetect) {
        requestCurrentLocation();
      }
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return { coords, label, source, locating, error, requestCurrentLocation, setManualLocation };
}
