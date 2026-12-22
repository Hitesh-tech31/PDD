import { useEffect, useState } from 'react';
import { Upload, Crosshair, Search, ChevronDown, ChevronUp } from 'lucide-react';
import { Modal } from '../common/Modal';
import { MapPicker } from '../map/MapPicker';
import {
  CONNECTOR_TYPES,
  DEFAULT_MAP_CENTER,
  DEVICE_TYPES,
  SHARING_TYPES,
} from '../../utils/constants';
import { chargerService } from '../../services/chargerService';
import { geoService } from '../../services/geoService';
import { extractErrorMessage } from '../../utils/formatters';
import { useToast } from '../../context/ToastContext';

function getSavedCoords() {
  try {
    const raw = localStorage.getItem('rechargeme_last_location');
    if (raw) {
      const p = JSON.parse(raw);
      if (typeof p?.lat === 'number' && typeof p?.lng === 'number') {
        return { lat: p.lat, lng: p.lng, label: p.label || '' };
      }
    }
  } catch {
    // ignore
  }
  return { lat: DEFAULT_MAP_CENTER.lat, lng: DEFAULT_MAP_CENTER.lng, label: '' };
}

function buildInitial() {
  const saved = getSavedCoords();
  return {
    title: '',
    device_type: 'power_bank',
    connector_types: ['usb_c'],
    capacity_mah: '',
    wattage: 20,
    cable_included: true,
    sharing_type: 'free',
    price_amount: 0,
    available_hours: '09:00 - 21:00',
    latitude: saved.lat,
    longitude: saved.lng,
    area_label: saved.label && !saved.label.startsWith('Default Area') ? saved.label : '',
    meeting_instructions: '',
    image_url: '',
    notes: '',
  };
}

function getBrowserPosition(options) {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(Object.assign(new Error('Unsupported'), { code: 0 }));
      return;
    }
    navigator.geolocation.getCurrentPosition(resolve, reject, options);
  });
}

export function ChargerFormModal({ open, onClose, initialData = null, onSaved }) {
  const toast = useToast();
  const [form, setForm] = useState(buildInitial);
  const [submitting, setSubmitting] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [resolvingArea, setResolvingArea] = useState(false);
  const [locating, setLocating] = useState(false);
  const [showMore, setShowMore] = useState(false);
  const [error, setError] = useState('');

  // Area search inside modal
  const [areaSearch, setAreaSearch] = useState('');
  const [areaResults, setAreaResults] = useState([]);
  const [searchingArea, setSearchingArea] = useState(false);

  useEffect(() => {
    if (!open) return;
    setError('');
    setAreaSearch('');
    setAreaResults([]);
    if (initialData) {
      setShowMore(
        Boolean(
          initialData.capacity_mah ||
            initialData.image_url ||
            initialData.notes ||
            initialData.sharing_type !== 'free'
        )
      );
      setForm({
        title: initialData.title || '',
        device_type: initialData.device_type || 'power_bank',
        connector_types: initialData.connector_types || ['usb_c'],
        capacity_mah: initialData.capacity_mah ?? '',
        wattage: initialData.wattage ?? 20,
        cable_included: Boolean(initialData.cable_included),
        sharing_type: initialData.sharing_type || 'free',
        price_amount: initialData.price_amount ?? 0,
        available_hours: initialData.available_hours || '09:00 - 21:00',
        latitude: initialData.location?.lat ?? DEFAULT_MAP_CENTER.lat,
        longitude: initialData.location?.lng ?? DEFAULT_MAP_CENTER.lng,
        area_label: initialData.area_label || '',
        meeting_instructions: initialData.meeting_instructions || '',
        image_url: initialData.image_url || '',
        notes: initialData.notes || '',
      });
    } else {
      setShowMore(false);
      setForm(buildInitial());
    }
  }, [open, initialData]);

  const toggleConnector = (val) => {
    setForm((prev) => {
      const exists = prev.connector_types.includes(val);
      if (exists && prev.connector_types.length === 1) return prev;
      return {
        ...prev,
        connector_types: exists
          ? prev.connector_types.filter((c) => c !== val)
          : [...prev.connector_types, val],
      };
    });
  };

  const handlePinChange = async (lat, lng, knownArea = null) => {
    setForm((prev) => ({
      ...prev,
      latitude: lat,
      longitude: lng,
      ...(knownArea ? { area_label: knownArea } : {}),
    }));
    if (knownArea) return;
    setResolvingArea(true);
    try {
      const res = await geoService.reverse(lat, lng);
      if (res?.area_label) {
        setForm((prev) => ({ ...prev, area_label: res.area_label }));
      }
    } catch {
      // Allow manual typing
    } finally {
      setResolvingArea(false);
    }
  };

  const useMyLocation = async () => {
    setLocating(true);
    try {
      const pos = await getBrowserPosition({
        enableHighAccuracy: true,
        timeout: 6000,
        maximumAge: 60000,
      });
      const lat = Number(pos.coords.latitude.toFixed(6));
      const lng = Number(pos.coords.longitude.toFixed(6));
      await handlePinChange(lat, lng);
      toast.success('Pin moved to your live location!');
      return;
    } catch (err) {
      if (err?.code !== 1 && navigator.geolocation) {
        try {
          const pos = await getBrowserPosition({
            enableHighAccuracy: false,
            timeout: 8000,
            maximumAge: 300000,
          });
          await handlePinChange(
            Number(pos.coords.latitude.toFixed(6)),
            Number(pos.coords.longitude.toFixed(6))
          );
          toast.success('Pin moved to your current area!');
          return;
        } catch {
          // continue to IP fallback
        }
      }
      try {
        const ip = await geoService.ipLocate();
        if (ip?.lat != null && ip?.lng != null) {
          await handlePinChange(ip.lat, ip.lng, ip.area_label || null);
          toast.info('Moved pin to your approximate city — drag it to the exact spot.');
          return;
        }
      } catch {
        // fall through
      }
      toast.error('Could not detect location. Use the area search box or click the map.');
    } finally {
      setLocating(false);
    }
  };

  const handleAreaSearch = async () => {
    const q = areaSearch.trim();
    if (q.length < 2) return;
    setSearchingArea(true);
    try {
      const res = await geoService.search(q, 5);
      setAreaResults(res.results || []);
      if (!res.results?.length) toast.info('No matching location found.');
    } catch {
      toast.error('Could not search that location right now.');
    } finally {
      setSearchingArea(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const res = await chargerService.uploadImage(file);
      setForm((prev) => ({ ...prev, image_url: res.url }));
      toast.success('Photo uploaded!');
    } catch (err) {
      toast.error(extractErrorMessage(err, 'Upload failed. Paste an image URL instead.'));
    } finally {
      setUploading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const payload = {
        ...form,
        capacity_mah: form.capacity_mah === '' ? null : Number(form.capacity_mah),
        wattage: Number(form.wattage),
        price_amount: form.sharing_type === 'free' ? 0 : Number(form.price_amount),
        image_url: form.image_url?.trim() || null,
      };
      if (initialData?.id) {
        await chargerService.update(initialData.id, payload);
        toast.success('Charger listing updated.');
      } else {
        await chargerService.create(payload);
        // Save location so Explore Map immediately finds the user's area too
        try {
          localStorage.setItem(
            'rechargeme_last_location',
            JSON.stringify({
              lat: Number(payload.latitude),
              lng: Number(payload.longitude),
              label: payload.area_label,
              source: 'map',
            })
          );
        } catch {
          // ignore
        }
        toast.success('Recharge point published!');
      }
      onSaved?.();
      onClose?.();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={initialData ? 'Edit Recharge Point' : 'Create a Recharge Point'}
      subtitle="Takes under 30 seconds. Your exact location stays hidden until you approve a request."
      maxWidth="max-w-2xl"
    >
      <form onSubmit={handleSubmit} className="space-y-5">
        {error && (
          <div className="rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700">
            {error}
          </div>
        )}

        {/* STEP 1: What are you sharing? */}
        <section className="space-y-3">
          <p className="text-xs font-extrabold uppercase tracking-wider text-emerald-600">
            1. What are you sharing?
          </p>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Title *</label>
            <input
              required
              minLength={3}
              className="input-field"
              placeholder="e.g., Anker 20,000mAh 65W Power Bank"
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
            />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Type *</label>
              <select
                className="input-field"
                value={form.device_type}
                onChange={(e) => setForm({ ...form, device_type: e.target.value })}
              >
                {DEVICE_TYPES.map((d) => (
                  <option key={d.value} value={d.value}>{d.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Wattage (W) *</label>
              <input
                type="number"
                required
                min={5}
                max={300}
                className="input-field"
                value={form.wattage}
                onChange={(e) => setForm({ ...form, wattage: e.target.value })}
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">Connectors *</label>
            <div className="flex flex-wrap gap-2">
              {CONNECTOR_TYPES.map((c) => {
                const active = form.connector_types.includes(c.value);
                return (
                  <button
                    type="button"
                    key={c.value}
                    onClick={() => toggleConnector(c.value)}
                    className={`rounded-xl px-3 py-1.5 text-xs font-semibold border transition ${
                      active
                        ? 'bg-emerald-50 border-emerald-500 text-emerald-700'
                        : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-50'
                    }`}
                  >
                    {c.label}
                  </button>
                );
              })}
            </div>
          </div>
        </section>

        {/* STEP 2: Where is it? */}
        <section className="space-y-2.5 pt-3 border-t border-slate-100">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="text-xs font-extrabold uppercase tracking-wider text-emerald-600">
              2. Where is it?
            </p>
            <button
              type="button"
              onClick={useMyLocation}
              disabled={locating}
              className="inline-flex items-center gap-1 rounded-lg bg-emerald-50 border border-emerald-200 px-2.5 py-1 text-xs font-semibold text-emerald-700 hover:bg-emerald-100 disabled:opacity-60"
            >
              <Crosshair className={`w-3.5 h-3.5 ${locating ? 'animate-spin' : ''}`} />
              {locating ? 'Locating...' : 'Use My Location'}
            </button>
          </div>

          <div className="relative">
            <div className="flex gap-1.5">
              <div className="relative flex-1">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  className="input-field !pl-9 !py-2 !text-xs"
                  placeholder="Search area/college/landmark (e.g., Thandalam, Chennai)"
                  value={areaSearch}
                  onChange={(e) => setAreaSearch(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      handleAreaSearch();
                    }
                  }}
                />
              </div>
              <button
                type="button"
                onClick={handleAreaSearch}
                disabled={searchingArea}
                className="btn-secondary !py-2 !px-3 !text-xs"
              >
                {searchingArea ? '...' : 'Search'}
              </button>
            </div>
            {areaResults.length > 0 && (
              <ul className="absolute left-0 right-0 mt-1 rounded-xl border border-slate-200 bg-white shadow-elevated z-[600] overflow-hidden divide-y divide-slate-100">
                {areaResults.map((item, idx) => (
                  <li key={idx}>
                    <button
                      type="button"
                      onClick={() => {
                        handlePinChange(item.lat, item.lng, item.area_label || item.label);
                        setAreaSearch(item.area_label || item.label);
                        setAreaResults([]);
                      }}
                      className="w-full text-left px-3 py-2 text-xs hover:bg-emerald-50"
                    >
                      <span className="font-semibold text-slate-900 block">{item.area_label}</span>
                      <span className="text-slate-500 truncate block">{item.label}</span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <MapPicker
            latitude={form.latitude}
            longitude={form.longitude}
            zoom={15}
            onChange={(lat, lng) => handlePinChange(lat, lng)}
          />
          <p className="text-[11px] text-slate-500">
            Click anywhere on the map or drag the green pin. Public users only see an approximate area around it.
          </p>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Public Area Label * {resolvingArea && <span className="text-slate-400">(detecting...)</span>}
            </label>
            <input
              required
              minLength={2}
              className="input-field"
              placeholder="e.g., Central Library Gate / Thandalam"
              value={form.area_label}
              onChange={(e) => setForm({ ...form, area_label: e.target.value })}
            />
          </div>
        </section>

        {/* STEP 3: Private pickup note */}
        <section className="space-y-2 pt-3 border-t border-slate-100">
          <p className="text-xs font-extrabold uppercase tracking-wider text-emerald-600">
            3. Private Pickup Instructions
          </p>
          <textarea
            required
            minLength={4}
            rows={2}
            className="input-field"
            placeholder="e.g., Meet at Main Gate bench / Counter 2. Show your 4-digit Pickup PIN."
            value={form.meeting_instructions}
            onChange={(e) => setForm({ ...form, meeting_instructions: e.target.value })}
          />
          <p className="text-[11px] text-slate-500">Hidden publicly — unlocked only after you approve a borrower.</p>
        </section>

        {/* OPTIONAL EXTRAS (collapsed for simplicity) */}
        <div className="pt-2 border-t border-slate-100">
          <button
            type="button"
            onClick={() => setShowMore((v) => !v)}
            className="w-full flex items-center justify-between rounded-xl bg-slate-50 hover:bg-slate-100 px-3.5 py-2.5 text-xs font-semibold text-slate-700 transition"
          >
            <span>
              More Options (Optional) —{' '}
              <span className="font-normal text-slate-500">
                {form.sharing_type === 'free' ? 'Free' : form.sharing_type} ·{' '}
                {form.cable_included ? 'Cable included' : 'No cable'} · {form.available_hours}
              </span>
            </span>
            {showMore ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>

          {showMore && (
            <div className="mt-3 space-y-3 rounded-xl border border-slate-100 p-3.5 bg-slate-50/40">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Capacity (mAh)</label>
                  <input
                    type="number"
                    min={500}
                    max={200000}
                    className="input-field"
                    placeholder="e.g., 20000"
                    value={form.capacity_mah}
                    onChange={(e) => setForm({ ...form, capacity_mah: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Sharing Terms</label>
                  <select
                    className="input-field"
                    value={form.sharing_type}
                    onChange={(e) => setForm({ ...form, sharing_type: e.target.value })}
                  >
                    {SHARING_TYPES.map((s) => (
                      <option key={s.value} value={s.value}>{s.label}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    {form.sharing_type === 'deposit'
                      ? 'Deposit ($)'
                      : form.sharing_type === 'paid'
                      ? 'Hourly Fee ($)'
                      : 'Amount ($)'}
                  </label>
                  <input
                    type="number"
                    step="0.5"
                    min={0}
                    disabled={form.sharing_type === 'free'}
                    className="input-field disabled:bg-slate-100"
                    value={form.sharing_type === 'free' ? 0 : form.price_amount}
                    onChange={(e) => setForm({ ...form, price_amount: e.target.value })}
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 items-center">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Available Hours</label>
                  <input
                    className="input-field"
                    value={form.available_hours}
                    onChange={(e) => setForm({ ...form, available_hours: e.target.value })}
                  />
                </div>
                <label className="flex items-center gap-2 text-sm font-medium text-slate-700 pt-4 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={form.cable_included}
                    onChange={(e) => setForm({ ...form, cable_included: e.target.checked })}
                    className="w-4 h-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
                  />
                  Charging cable included
                </label>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Photo URL or Upload</label>
                  <div className="flex gap-2">
                    <input
                      className="input-field"
                      placeholder="https://..."
                      value={form.image_url}
                      onChange={(e) => setForm({ ...form, image_url: e.target.value })}
                    />
                    <label className="btn-secondary !px-3 cursor-pointer shrink-0" title="Upload photo">
                      <Upload className="w-4 h-4" />
                      <input
                        type="file"
                        accept="image/*"
                        className="hidden"
                        onChange={handleFileUpload}
                        disabled={uploading}
                      />
                    </label>
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Lending Rules / Notes</label>
                  <input
                    className="input-field"
                    placeholder="e.g., Use inside library only"
                    value={form.notes}
                    onChange={(e) => setForm({ ...form, notes: e.target.value })}
                  />
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="flex justify-end gap-3 pt-2 border-t border-slate-100">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn-primary" disabled={submitting || uploading}>
            {submitting ? 'Saving...' : initialData ? 'Save Changes' : 'Publish Recharge Point'}
          </button>
        </div>
      </form>
    </Modal>
  );
}
