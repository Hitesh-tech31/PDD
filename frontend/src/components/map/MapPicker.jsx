import { useEffect } from 'react';
import { MapContainer, TileLayer, Marker, useMapEvents, useMap } from 'react-leaflet';
import L from 'leaflet';

const pickerIcon = L.divIcon({
  className: 'rechargeme-pin',
  iconSize: [34, 34],
  iconAnchor: [17, 17],
  html: `<div style="width:34px;height:34px;border-radius:9999px;background:#10B981;border:3px solid #fff;box-shadow:0 4px 12px rgba(15,23,42,0.3);display:flex;align-items:center;justify-content:center;color:#fff;font-size:15px;">📍</div>`,
});

function ClickHandler({ onChange }) {
  useMapEvents({
    click(e) {
      onChange(Number(e.latlng.lat.toFixed(6)), Number(e.latlng.lng.toFixed(6)));
    },
  });
  return null;
}

function ResizeAndCenter({ lat, lng, zoom }) {
  const map = useMap();

  useEffect(() => {
    const t = setTimeout(() => map.invalidateSize(), 180);
    return () => clearTimeout(t);
  }, [map]);

  useEffect(() => {
    map.setView([lat, lng], zoom ?? map.getZoom(), { animate: true });
  }, [lat, lng, zoom, map]);

  return null;
}

export function MapPicker({ latitude, longitude, zoom = 15, onChange }) {
  return (
    <div className="h-56 w-full rounded-xl overflow-hidden border border-slate-200 bg-slate-100">
      <MapContainer center={[latitude, longitude]} zoom={zoom} className="h-full w-full">
        <TileLayer
          attribution='&copy; OpenStreetMap contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <ResizeAndCenter lat={latitude} lng={longitude} zoom={zoom} />
        <ClickHandler onChange={onChange} />
        <Marker
          position={[latitude, longitude]}
          icon={pickerIcon}
          draggable
          eventHandlers={{
            dragend: (e) => {
              const pos = e.target.getLatLng();
              onChange(Number(pos.lat.toFixed(6)), Number(pos.lng.toFixed(6)));
            },
          }}
        />
      </MapContainer>
    </div>
  );
}
