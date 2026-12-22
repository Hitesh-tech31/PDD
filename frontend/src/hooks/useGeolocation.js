import { useCallback, useEffect, useState } from 'react';
import { DEFAULT_MAP_CENTER } from '../utils/constants';
import { geoService } from '../services/geoService';

const LOCATION_STORAGE_KEY = 'rechargeme_last_location';

function loadSavedLocation() {
  try {
    const raw = localStorage.getItem(LOCATION_STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    if (
      typeof parsed?.lat === 'number' &&
      typeof parsed?.lng === 'number' &&
      !Number.isNaN(parsed.lat) &&
      !Number.isNaN(parsed.lng)
    ) {
      return parsed;
    }
  } catch {
    // Ignore storage errors
  }
  return null;
}

function saveLocation(loc) {
  try {
    localStorage.setItem(LOCATION_STORAGE_KEY, JSON.stringify(loc));
  } catch {
    // Ignore storage errors
  }
}

function getBrowserPosition(options) {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(Object.assign(new Error('Geolocation unsupported'), { code: 0 }));
      return;
    }
    navigator.geolocation.getCurrentPosition(resolve, reject, options);
  });
}

export function useGeolocation({ autoDetect = false } = {}) {
  const initial = loadSavedLocation();
  const [coords, setCoords] = useState(
    initial ? { lat: initial.lat, lng: initial.lng } : DEFAULT_MAP_CENTER
  );
  const [label, setLabel] = useState(initial?.label || 'Default Area (Bengaluru)');
  const [source, setSource] = useState(initial?.source || 'default'); // 'default' | 'gps' | 'network' | 'search' | 'map'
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
      saveLocation({ lat: cleanLat, lng: cleanLng, source: src, label: knownLabel });
      return knownLabel;
    }

    const fallback = `${cleanLat.toFixed(3)}, ${cleanLng.toFixed(3)}`;
    setLabel(fallback);
    saveLocation({ lat: cleanLat, lng: cleanLng, source: src, label: fallback });

    try {
      const rev = await geoService.reverse(cleanLat, cleanLng);
      const niceLabel = rev?.area_label || rev?.label || fallback;
      setLabel(niceLabel);
      saveLocation({ lat: cleanLat, lng: cleanLng, source: src, label: niceLabel });
      return niceLabel;
    } catch {
      return fallback;
    }
  }, []);

  /**
   * 3-step live location detection:
   * 1. Browser GPS (high accuracy, quick 6s timeout)
   * 2. Browser Wi-Fi / Network positioning (low accuracy, fixes Windows laptops)
   * 3. Backend IP-based approximate city lookup (handles denied/unavailable GPS)
   */
  const requestCurrentLocation = useCallback(async () => {
    setLocating(true);
    setError(null);

    // Stage 1: High-accuracy GPS
    try {
      const pos = await getBrowserPosition({
        enableHighAccuracy: true,
        timeout: 6000,
        maximumAge: 60000,
      });
      await commitLocation(pos.coords.latitude, pos.coords.longitude, 'gps');
      setLocating(false);
      return { ok: true, source: 'gps', lat: pos.coords.latitude, lng: pos.coords.longitude };
    } catch (err) {
      // Stage 2: If not explicitly denied, retry low-accuracy (Wi-Fi/OS positioning)
      if (err?.code !== 1 && navigator.geolocation) {
        try {
          const pos = await getBrowserPosition({
            enableHighAccuracy: false,
            timeout: 8000,
            maximumAge: 300000,
          });
          await commitLocation(pos.coords.latitude, pos.coords.longitude, 'gps');
          setLocating(false);
          return { ok: true, source: 'gps', lat: pos.coords.latitude, lng: pos.coords.longitude };
        } catch {
          // Fall through to Stage 3
        }
      }

      // Stage 3: Approximate city via backend IP lookup
      try {
        const ipRes = await geoService.ipLocate();
        if (ipRes?.lat != null && ipRes?.lng != null) {
          const area = ipRes.area_label || 'Approximate City';
          await commitLocation(ipRes.lat, ipRes.lng, 'network', area);
          setError(
            err?.code === 1
              ? `Browser location permission is blocked. Showing approximate area (${area}) instead — allow location in your browser bar for exact GPS, or search your area.`
              : `Exact GPS was unavailable. Showing approximate area (${area}) — or search your exact neighborhood above.`
          );
          setLocating(false);
          return { ok: true, source: 'network', lat: ipRes.lat, lng: ipRes.lng };
        }
      } catch {
        // Fall through to user message
      }

      setError(
        err?.code === 1
          ? 'Location permission denied. Allow location in the browser address bar or search your area above.'
          : 'Could not detect your location automatically. Type your area or city in the search box above.'
      );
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

  // Auto-detect once on mount if requested and user has no saved real location yet
  useEffect(() => {
    if (autoDetect && !initial) {
      requestCurrentLocation();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return {
    coords,
    label,
    source,
    locating,
    error,
    setError,
    requestCurrentLocation,
    setManualLocation,
  };
}
