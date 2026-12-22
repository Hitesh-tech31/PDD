import { useEffect, useRef, useState } from 'react';
import {
  MapContainer,
  TileLayer,
  Marker,
  Popup,
  Circle,
  Polyline,
  useMap,
  useMapEvents,
} from 'react-leaflet';
import L from 'leaflet';
import { Crosshair, Navigation, RefreshCw, Zap } from 'lucide-react';
import { formatDistance, formatSharingLabel } from '../../utils/formatters';

function createPinIcon(status, selected = false, isOwner = false) {
  const color = isOwner
    ? '#0EA5E9'
    : status === 'available'
    ? '#10B981'
    : status === 'in_use'
    ? '#F59E0B'
    : '#64748B';
  const size = selected ? 40 : 34;
  const ring = selected
    ? '0 0 0 5px rgba(16,185,129,0.28), 0 6px 16px rgba(15,23,42,0.28)'
    : '0 4px 12px rgba(15,23,42,0.25)';
  return L.divIcon({
    className: 'rechargeme-pin',
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
    popupAnchor: [0, -size / 2],
    html: `<div style="width:${size}px;height:${size}px;border-radius:9999px;background:${color};border:3px solid #fff;box-shadow:${ring};display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:15px;">⚡</div>`,
  });
}

function createUserIcon() {
  return L.divIcon({
    className: 'rechargeme-pin',
    iconSize: [22, 22],
    iconAnchor: [11, 11],
    html: `<div style="width:22px;height:22px;border-radius:9999px;background:#2563EB;border:3px solid #fff;box-shadow:0 0 0 7px rgba(37,99,235,0.24);"></div>`,
  });
}

function haversineMeters(lat1, lng1, lat2, lng2) {
  const R = 6371000;
  const toRad = (v) => (v * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLng = toRad(lng2 - lng1);
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) ** 2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(Math.max(0, 1 - a)));
}

function MapController({ center, radiusKm, showAll, chargers, onMapMoved }) {
  const map = useMap();
  const lastSyncRef = useRef('');

  useEffect(() => {
    const timer = setTimeout(() => map.invalidateSize(), 150);
    return () => clearTimeout(timer);
  }, [map]);

  useEffect(() => {
    const key = showAll
      ? `all:${chargers.map((c) => c.id).join(',')}`
      : `${center.lat.toFixed(4)},${center.lng.toFixed(4)}:${radiusKm}`;

    if (lastSyncRef.current === key) return;
    lastSyncRef.current = key;

    if (showAll && chargers.length > 0) {
      const points = [
        [center.lat, center.lng],
        ...chargers.map((c) => [c.location.lat, c.location.lng]),
      ];
      map.fitBounds(L.latLngBounds(points), { padding: [50, 50], maxZoom: 14, animate: true });
      return;
    }

    if (showAll) {
      map.setView([center.lat, center.lng], 6, { animate: true });
      return;
    }

    const rMeters = Number(radiusKm) * 1000;
    const dLat = rMeters / 111320;
    const dLng = rMeters / (111320 * Math.max(0.1, Math.cos((center.lat * Math.PI) / 180)));
    const bounds = L.latLngBounds(
      [center.lat - dLat, center.lng - dLng],
      [center.lat + dLat, center.lng + dLng]
    );
    map.fitBounds(bounds, { padding: [28, 28], maxZoom: 16, animate: true });
  }, [center.lat, center.lng, radiusKm, showAll, chargers, map]);

  useMapEvents({
    moveend() {
      if (!onMapMoved) return;
      const mc = map.getCenter();
      const dist = haversineMeters(center.lat, center.lng, mc.lat, mc.lng);
      if (dist > 600) {
        onMapMoved({ lat: Number(mc.lat.toFixed(6)), lng: Number(mc.lng.toFixed(6)) });
      } else {
        onMapMoved(null);
      }
    },
  });

  return null;
}

function SelectedMarkerFocus({ selectedId, markerRefs, chargers }) {
  const map = useMap();
  useEffect(() => {
    if (!selectedId) return;
    const target = chargers.find((c) => c.id === selectedId);
    const marker = markerRefs.current[selectedId];
    if (target) {
      map.panTo([target.location.lat, target.location.lng], { animate: true });
    }
    if (marker && typeof marker.openPopup === 'function') {
      marker.openPopup();
    }
  }, [selectedId, chargers, markerRefs, map]);
  return null;
}

export function ChargerMap({
  center,
  locationLabel = '',
  locationSource = 'default',
  radiusKm = 5,
  showAll = false,
  chargers = [],
  currentUserId = null,
  selectedId = null,
  onSelect,
  onRequest,
  onShowRoute,
  onSearchArea,
  onRecenter,
  locating = false,
  updating = false,
  route = null,
}) {
  const markerRefs = useRef({});
  const [movedCenter, setMovedCenter] = useState(null);

  const handleSearchThisArea = () => {
    if (!movedCenter || !onSearchArea) return;
    const target = movedCenter;
    setMovedCenter(null);
    onSearchArea(target.lat, target.lng);
  };

  const userSourceText =
    locationSource === 'gps'
      ? 'Live GPS location'
      : locationSource === 'network'
      ? 'Approximate network location'
      : locationSource === 'search'
      ? 'Searched location'
      : locationSource === 'map'
      ? 'Map center'
      : 'Default area';

  return (
    <div className="relative h-full w-full rounded-2xl overflow-hidden border border-slate-200 shadow-soft bg-slate-100">
      <MapContainer
        center={[center.lat, center.lng]}
        zoom={12}
        className="h-full w-full min-h-[420px]"
        scrollWheelZoom
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        <MapController
          center={center}
          radiusKm={radiusKm}
          showAll={showAll}
          chargers={chargers}
          onMapMoved={showAll ? null : setMovedCenter}
        />

        <SelectedMarkerFocus
          selectedId={selectedId}
          markerRefs={markerRefs}
          chargers={chargers}
        />

        {!showAll && (
          <Circle
            center={[center.lat, center.lng]}
            radius={Number(radiusKm) * 1000}
            pathOptions={{
              color: '#10B981',
              fillColor: '#10B981',
              fillOpacity: 0.06,
              weight: 1.5,
              dashArray: '6 6',
            }}
          />
        )}

        {/* User marker */}
        <Marker position={[center.lat, center.lng]} icon={createUserIcon()}>
          <Popup>
            <div className="text-xs space-y-0.5">
              <p className="font-bold text-slate-900 m-0">{userSourceText}</p>
              {locationLabel && <p className="text-slate-600 m-0">{locationLabel}</p>}
            </div>
          </Popup>
        </Marker>

        {/* Charger markers */}
        {chargers.map((charger) => {
          const isOwner = Boolean(currentUserId && charger.owner_id === currentUserId);
          return (
            <Marker
              key={charger.id}
              ref={(el) => {
                if (el) markerRefs.current[charger.id] = el;
              }}
              position={[charger.location.lat, charger.location.lng]}
              icon={createPinIcon(charger.status, selectedId === charger.id, isOwner)}
              eventHandlers={{
                click: () => onSelect?.(charger),
              }}
            >
              <Popup>
                <div className="w-56 space-y-2 p-0.5">
                  <div>
                    <p className="font-bold text-slate-900 text-sm leading-snug m-0">{charger.title}</p>
                    <p className="text-xs text-slate-500 m-0 mt-0.5">
                      {charger.area_label}
                      {!charger.location.is_exact && ' (approx.)'}
                    </p>
                  </div>
                  <div className="flex items-center justify-between text-xs text-slate-700">
                    <span className="inline-flex items-center gap-1 font-semibold">
                      <Zap className="w-3.5 h-3.5 text-emerald-600" />
                      {charger.wattage}W
                    </span>
                    <span>{formatSharingLabel(charger.sharing_type, charger.price_amount)}</span>
                  </div>
                  {charger.distance_km != null && (
                    <p className="text-xs text-slate-500 m-0">
                      {formatDistance(charger.distance_km)} · ~{charger.walking_eta_minutes || 1} min walk
                    </p>
                  )}
                  <div className="flex items-center gap-2 pt-1">
                    {onShowRoute && !isOwner && (
                      <button
                        type="button"
                        onClick={() => onShowRoute(charger)}
                        className="flex-1 inline-flex items-center justify-center gap-1 rounded-lg border border-slate-200 px-2 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                      >
                        <Navigation className="w-3 h-3" /> Route
                      </button>
                    )}
                    {isOwner ? (
                      <span className="flex-1 text-center rounded-lg bg-sky-50 border border-sky-200 px-2 py-1.5 text-xs font-semibold text-sky-700">
                        Your Listing
                      </span>
                    ) : (
                      onRequest &&
                      charger.status === 'available' && (
                        <button
                          type="button"
                          onClick={() => onRequest(charger)}
                          className="flex-1 rounded-lg bg-emerald-500 px-2 py-1.5 text-xs font-semibold text-white hover:bg-emerald-600"
                        >
                          Request
                        </button>
                      )
                    )}
                  </div>
                </div>
              </Popup>
            </Marker>
          );
        })}

        {/* Walking route polyline */}
        {route?.geometry?.length > 1 && (
          <Polyline
            positions={route.geometry}
            pathOptions={{
              color: '#0EA5E9',
              weight: 4,
              opacity: 0.85,
              dashArray: route.source === 'estimate' ? '6 8' : undefined,
            }}
          />
        )}
      </MapContainer>

      {/* Top-center: Search This Area button appears after dragging map */}
      {movedCenter && onSearchArea && !showAll && (
        <button
          type="button"
          onClick={handleSearchThisArea}
          className="absolute top-3 left-1/2 -translate-x-1/2 z-[450] inline-flex items-center gap-1.5 rounded-full bg-slate-900 text-white px-4 py-2 text-xs font-semibold shadow-elevated hover:bg-emerald-600 transition"
        >
          <RefreshCw className="w-3.5 h-3.5" /> Search this area
        </button>
      )}

      {/* Top-right: subtle updating pill */}
      {updating && (
        <div className="absolute top-3 right-3 z-[450] bg-white/95 backdrop-blur border border-slate-200 rounded-full px-3 py-1 text-[11px] font-semibold text-slate-600 shadow-soft flex items-center gap-1.5">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          Updating...
        </div>
      )}

      {/* Bottom-left: Walking route summary */}
      {route && (
        <div className="absolute bottom-3 left-3 z-[450] bg-white/95 backdrop-blur border border-slate-200 rounded-xl px-3.5 py-2 shadow-soft text-xs flex items-center gap-2">
          <Navigation className="w-3.5 h-3.5 text-sky-600" />
          <span className="font-semibold text-slate-800">
            {route.distance_km} km · ~{route.duration_minutes} min walk
          </span>
          <span className="text-slate-400">
            ({route.destination_is_exact ? 'Exact pin' : 'Approx. area'})
          </span>
        </div>
      )}

      {/* Bottom-right: Recenter on My Location */}
      {onRecenter && (
        <button
          type="button"
          onClick={() => {
            setMovedCenter(null);
            onRecenter();
          }}
          disabled={locating}
          title="Use my live location"
          aria-label="Use my live location"
          className="absolute bottom-7 right-3 z-[450] w-10 h-10 rounded-full bg-white border border-slate-200 shadow-elevated flex items-center justify-center text-slate-700 hover:text-emerald-600 hover:border-emerald-300 disabled:opacity-60 transition"
        >
          <Crosshair className={`w-5 h-5 ${locating ? 'animate-spin text-emerald-600' : ''}`} />
        </button>
      )}
    </div>
  );
}
