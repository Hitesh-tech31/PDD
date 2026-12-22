import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Search,
  Crosshair,
  SlidersHorizontal,
  Map as MapIcon,
  List,
  ShieldCheck,
  X,
  MapPin,
  Plus,
  Globe,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { useGeolocation } from '../../hooks/useGeolocation';
import { chargerService } from '../../services/chargerService';
import { geoService } from '../../services/geoService';
import { ChargerMap } from '../../components/map/ChargerMap';
import { ChargerCard } from '../../components/chargers/ChargerCard';
import { BorrowRequestModal } from '../../components/requests/BorrowRequestModal';
import { ErrorBanner, EmptyState } from '../../components/common/UIComponents';
import { PublicNavbar } from '../../components/layout/PublicLayout';
import {
  CONNECTOR_TYPES,
  DEVICE_TYPES,
  RADIUS_OPTIONS,
  SHARING_TYPES,
  WATTAGE_TIERS,
} from '../../utils/constants';
import { extractErrorMessage } from '../../utils/formatters';

export function ExplorePage() {
  const { user, isAuthenticated } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  // Auto-detect live location on first visit if user has no saved location yet
  const {
    coords,
    label: locationLabel,
    source: locationSource,
    locating,
    error: geoError,
    requestCurrentLocation,
    setManualLocation,
  } = useGeolocation({ autoDetect: true });

  const [chargers, setChargers] = useState([]);
  const [initialLoaded, setInitialLoaded] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [viewMode, setViewMode] = useState('split'); // 'split' | 'list' | 'map'
  const [showFilters, setShowFilters] = useState(false);

  const [selectedCharger, setSelectedCharger] = useState(null);
  const [requestTarget, setRequestTarget] = useState(null);
  const [route, setRoute] = useState(null);

  // Live address autocomplete
  const [addressQuery, setAddressQuery] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [searchingAddr, setSearchingAddr] = useState(false);
  const skipNextAutocomplete = useRef(false);

  // Filters (keep default super simple: 10 km, available only)
  const [filters, setFilters] = useState({
    q: '',
    radius: 10, // number in km OR 'all'
    device_type: '',
    connector_type: '',
    wattage_tier: '',
    sharing_type: '',
    available_only: true,
    min_rating: '',
  });

  const showAll = filters.radius === 'all';

  const activeFilterCount = useMemo(() => {
    let n = 0;
    if (filters.device_type) n += 1;
    if (filters.connector_type) n += 1;
    if (filters.wattage_tier) n += 1;
    if (filters.sharing_type) n += 1;
    if (filters.min_rating) n += 1;
    if (filters.q.trim()) n += 1;
    if (!filters.available_only) n += 1;
    return n;
  }, [filters]);

  const fetchNearby = useCallback(async () => {
    setError('');
    setLoading(true);
    try {
      const tier = WATTAGE_TIERS.find((t) => t.value === filters.wattage_tier);
      const data = await chargerService.listNearby({
        lat: coords.lat,
        lng: coords.lng,
        radius_km: showAll ? 50 : Number(filters.radius),
        all_locations: showAll ? true : undefined,
        device_type: filters.device_type || undefined,
        connector_type: filters.connector_type || undefined,
        sharing_type: filters.sharing_type || undefined,
        min_wattage: tier?.min,
        max_wattage: tier?.max,
        status: filters.available_only ? 'available' : 'all',
        min_rating: filters.min_rating ? Number(filters.min_rating) : undefined,
        q: filters.q.trim() || undefined,
      });
      setChargers(data);
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to load nearby chargers.'));
    } finally {
      setLoading(false);
      setInitialLoaded(true);
    }
  }, [coords.lat, coords.lng, filters, showAll]);

  useEffect(() => {
    fetchNearby();
  }, [fetchNearby]);

  // Real debounced address autocomplete while typing
  useEffect(() => {
    const trimmed = addressQuery.trim();
    if (skipNextAutocomplete.current) {
      skipNextAutocomplete.current = false;
      return undefined;
    }
    if (trimmed.length < 3) {
      setSuggestions([]);
      return undefined;
    }
    const timer = setTimeout(async () => {
      setSearchingAddr(true);
      try {
        const res = await geoService.search(trimmed, 5);
        setSuggestions(res.results || []);
      } catch {
        // Silent while typing; explicit Go click shows toast
      } finally {
        setSearchingAddr(false);
      }
    }, 380);
    return () => clearTimeout(timer);
  }, [addressQuery]);

  const handleAddressSearch = async (e) => {
    e.preventDefault();
    const trimmed = addressQuery.trim();
    if (trimmed.length < 2) return;
    setSearchingAddr(true);
    try {
      const res = await geoService.search(trimmed, 5);
      const list = res.results || [];
      setSuggestions(list);
      if (!list.length) {
        toast.info('No matching location found. Try adding your city name.');
      } else if (list.length === 1) {
        pickSuggestion(list[0]);
      }
    } catch (err) {
      toast.error(extractErrorMessage(err, 'Address lookup failed.'));
    } finally {
      setSearchingAddr(false);
    }
  };

  const pickSuggestion = (item) => {
    skipNextAutocomplete.current = true;
    const niceLabel = item.area_label || item.label;
    setManualLocation(item.lat, item.lng, niceLabel, 'search');
    setAddressQuery(niceLabel);
    setSuggestions([]);
    setRoute(null);
    if (showAll) setFilters((prev) => ({ ...prev, radius: 10 }));
  };

  const handleDetectLocation = async () => {
    setRoute(null);
    setSuggestions([]);
    const res = await requestCurrentLocation();
    if (res?.ok && res.source === 'gps') {
      toast.success('Live location detected!');
    } else if (res?.ok && res.source === 'network') {
      toast.info('Using approximate city location. Search your exact area if needed.');
    }
  };

  const handleSearchThisArea = (lat, lng) => {
    setRoute(null);
    setManualLocation(lat, lng, null, 'map');
  };

  const handleRequestClick = (charger) => {
    if (!isAuthenticated) {
      toast.info('Please sign in to send a borrow request.');
      navigate('/login');
      return;
    }
    if (user?.id && charger.owner_id === user.id) {
      toast.info('This is your own listing.');
      return;
    }
    setRequestTarget(charger);
  };

  const handleShowRoute = async (charger) => {
    setSelectedCharger(charger);
    try {
      const data = await geoService.route({
        fromLat: coords.lat,
        fromLng: coords.lng,
        chargerId: charger.id,
      });
      setRoute(data);
      if (viewMode === 'list') setViewMode('split');
    } catch (err) {
      toast.error(extractErrorMessage(err, 'Could not calculate walking route.'));
    }
  };

  const resetFilters = () => {
    setFilters({
      q: '',
      radius: 10,
      device_type: '',
      connector_type: '',
      wattage_tier: '',
      sharing_type: '',
      available_only: true,
      min_rating: '',
    });
  };

  const locationBadgeStyle =
    locationSource === 'gps'
      ? 'bg-emerald-50 border-emerald-200 text-emerald-800'
      : locationSource === 'network'
      ? 'bg-amber-50 border-amber-200 text-amber-800'
      : 'bg-sky-50 border-sky-200 text-sky-800';

  const locationSourceTag =
    locationSource === 'gps'
      ? 'Live GPS'
      : locationSource === 'network'
      ? 'Approx. Network'
      : locationSource === 'search'
      ? 'Selected Area'
      : locationSource === 'map'
      ? 'Map Center'
      : 'Default';

  const content = (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">Find Charging Points</h1>
          <div className="flex flex-wrap items-center gap-2 mt-1.5">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold ${locationBadgeStyle}`}
            >
              <MapPin className="w-3.5 h-3.5 shrink-0" />
              {locationSourceTag}: {locationLabel}
            </span>
            <span className="text-xs text-slate-500 inline-flex items-center gap-1">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
              Exact pin unlocks after approval
            </span>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1">
            <button
              onClick={() => setViewMode('split')}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                viewMode === 'split' ? 'bg-emerald-500 text-white' : 'text-slate-600 hover:bg-slate-50'
              }`}
            >
              Split
            </button>
            <button
              onClick={() => setViewMode('map')}
              className={`inline-flex items-center gap-1 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                viewMode === 'map' ? 'bg-emerald-500 text-white' : 'text-slate-600 hover:bg-slate-50'
              }`}
            >
              <MapIcon className="w-3.5 h-3.5" /> Map
            </button>
            <button
              onClick={() => setViewMode('list')}
              className={`inline-flex items-center gap-1 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                viewMode === 'list' ? 'bg-emerald-500 text-white' : 'text-slate-600 hover:bg-slate-50'
              }`}
            >
              <List className="w-3.5 h-3.5" /> List
            </button>
          </div>
          <Link to="/chargers?new=1" className="btn-secondary !py-2 !px-3.5 !text-xs">
            <Plus className="w-3.5 h-3.5 text-emerald-600" /> Add Charger
          </Link>
        </div>
      </div>

      {/* Simple 1-Row Search Bar */}
      <div className="card p-3.5 space-y-3">
        <div className="grid grid-cols-1 md:grid-cols-12 gap-2.5">
          {/* Live Area / Address Search */}
          <div className="relative md:col-span-5">
            <form onSubmit={handleAddressSearch} className="flex gap-1.5">
              <div className="relative flex-1">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  className="input-field !pl-9 !pr-8"
                  placeholder="Type your area or city (e.g., Thandalam, Chennai)"
                  value={addressQuery}
                  onChange={(e) => setAddressQuery(e.target.value)}
                />
                {addressQuery && (
                  <button
                    type="button"
                    onClick={() => {
                      setAddressQuery('');
                      setSuggestions([]);
                    }}
                    className="absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-700"
                    aria-label="Clear search"
                  >
                    <X className="w-4 h-4" />
                  </button>
                )}
              </div>
              <button type="submit" className="btn-secondary !px-3 !text-xs" disabled={searchingAddr}>
                {searchingAddr ? '...' : 'Find'}
              </button>
            </form>
            {suggestions.length > 0 && (
              <ul className="absolute left-0 right-0 mt-1.5 rounded-xl border border-slate-200 bg-white shadow-elevated z-[600] overflow-hidden divide-y divide-slate-100">
                {suggestions.map((s, idx) => (
                  <li key={idx}>
                    <button
                      type="button"
                      onClick={() => pickSuggestion(s)}
                      className="w-full text-left px-3.5 py-2.5 text-xs hover:bg-emerald-50 text-slate-700"
                    >
                      <span className="font-semibold text-slate-900 block">{s.area_label}</span>
                      <span className="text-slate-500 truncate block">{s.label}</span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Radius (Always Visible!) */}
          <div className="md:col-span-2">
            <select
              aria-label="Search radius"
              className="input-field !text-xs !font-semibold"
              value={filters.radius}
              onChange={(e) => {
                const v = e.target.value;
                setFilters({ ...filters, radius: v === 'all' ? 'all' : Number(v) });
                setRoute(null);
              }}
            >
              {RADIUS_OPTIONS.map((r) => (
                <option key={r.value} value={r.value}>
                  {r.value === 'all' ? 'Show All Areas' : `Within ${r.label}`}
                </option>
              ))}
            </select>
          </div>

          {/* Use My Location */}
          <div className="md:col-span-3">
            <button
              type="button"
              onClick={handleDetectLocation}
              disabled={locating}
              className="btn-primary w-full !text-xs"
            >
              <Crosshair className={`w-4 h-4 ${locating ? 'animate-spin' : ''}`} />
              {locating ? 'Detecting location...' : 'Use My Location'}
            </button>
          </div>

          {/* More Filters toggle */}
          <div className="md:col-span-2">
            <button
              type="button"
              onClick={() => setShowFilters((v) => !v)}
              className={`btn-secondary w-full !text-xs ${
                activeFilterCount > 0 ? 'border-emerald-300 bg-emerald-50 text-emerald-800' : ''
              }`}
            >
              <SlidersHorizontal className="w-3.5 h-3.5" />
              Filters{activeFilterCount > 0 ? ` (${activeFilterCount})` : ''}
            </button>
          </div>
        </div>

        {geoError && (
          <div className="rounded-xl bg-amber-50 border border-amber-200 px-3 py-2 text-xs text-amber-800">
            {geoError}
          </div>
        )}

        {/* Optional Extra Filters */}
        {showFilters && (
          <div className="pt-3 border-t border-slate-100 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3 items-end">
            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">Keyword</label>
              <input
                className="input-field !py-2 !text-xs"
                placeholder="Cafe, Anker, library..."
                value={filters.q}
                onChange={(e) => setFilters({ ...filters, q: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">Device Type</label>
              <select
                className="input-field !py-2 !text-xs"
                value={filters.device_type}
                onChange={(e) => setFilters({ ...filters, device_type: e.target.value })}
              >
                <option value="">All devices</option>
                {DEVICE_TYPES.map((d) => (
                  <option key={d.value} value={d.value}>{d.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">Connector</label>
              <select
                className="input-field !py-2 !text-xs"
                value={filters.connector_type}
                onChange={(e) => setFilters({ ...filters, connector_type: e.target.value })}
              >
                <option value="">All connectors</option>
                {CONNECTOR_TYPES.map((c) => (
                  <option key={c.value} value={c.value}>{c.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">Wattage</label>
              <select
                className="input-field !py-2 !text-xs"
                value={filters.wattage_tier}
                onChange={(e) => setFilters({ ...filters, wattage_tier: e.target.value })}
              >
                {WATTAGE_TIERS.map((w) => (
                  <option key={w.value} value={w.value}>{w.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">Sharing Terms</label>
              <select
                className="input-field !py-2 !text-xs"
                value={filters.sharing_type}
                onChange={(e) => setFilters({ ...filters, sharing_type: e.target.value })}
              >
                <option value="">All terms</option>
                {SHARING_TYPES.map((s) => (
                  <option key={s.value} value={s.value}>{s.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">Min Rating</label>
              <select
                className="input-field !py-2 !text-xs"
                value={filters.min_rating}
                onChange={(e) => setFilters({ ...filters, min_rating: e.target.value })}
              >
                <option value="">Any rating</option>
                <option value="3">3.0+ stars</option>
                <option value="4">4.0+ stars</option>
                <option value="4.5">4.5+ stars</option>
              </select>
            </div>
            <div className="sm:col-span-2 lg:col-span-6 flex flex-wrap items-center justify-between gap-2 pt-1">
              <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer">
                <input
                  type="checkbox"
                  checked={filters.available_only}
                  onChange={(e) => setFilters({ ...filters, available_only: e.target.checked })}
                  className="w-4 h-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
                />
                Available Now only
              </label>
              <button
                type="button"
                onClick={resetFilters}
                className="text-xs font-semibold text-slate-500 hover:text-slate-800 inline-flex items-center gap-1"
              >
                <X className="w-3.5 h-3.5" /> Reset Filters
              </button>
            </div>
          </div>
        )}
      </div>

      <ErrorBanner message={error} onRetry={fetchNearby} />

      {/* Always-mounted Split / Map / List Results */}
      <div className={`grid gap-5 ${viewMode === 'split' ? 'grid-cols-1 lg:grid-cols-12' : 'grid-cols-1'}`}>
        {viewMode !== 'map' && (
          <div className={`${viewMode === 'split' ? 'lg:col-span-5' : ''} space-y-3 max-h-[610px] overflow-y-auto pr-1`}>
            <div className="flex items-center justify-between">
              <p className="text-xs font-semibold text-slate-500">
                {!initialLoaded && loading
                  ? 'Finding charging points...'
                  : `${chargers.length} charging ${chargers.length === 1 ? 'point' : 'points'} ${
                      showAll ? 'found (nearest first)' : `within ${filters.radius} km`
                    }`}
              </p>
              {!showAll && chargers.length > 0 && (
                <button
                  type="button"
                  onClick={() => setFilters((prev) => ({ ...prev, radius: 'all' }))}
                  className="text-xs font-semibold text-emerald-600 hover:underline"
                >
                  Show all areas
                </button>
              )}
            </div>

            {initialLoaded && !chargers.length ? (
              <EmptyState
                icon={MapPin}
                title={showAll ? 'No charging points match your filters' : `No chargers within ${filters.radius} km`}
                description={
                  showAll
                    ? 'Try resetting your extra filters or create the first charger listing in this area.'
                    : 'Chargers may exist slightly farther away. Click below to view every available charger sorted nearest first.'
                }
                action={
                  <div className="flex flex-wrap items-center justify-center gap-2">
                    {!showAll && (
                      <button
                        type="button"
                        onClick={() => setFilters((prev) => ({ ...prev, radius: 'all' }))}
                        className="btn-primary !text-xs"
                      >
                        <Globe className="w-3.5 h-3.5" /> Show All Chargers
                      </button>
                    )}
                    {activeFilterCount > 0 && (
                      <button type="button" onClick={resetFilters} className="btn-secondary !text-xs">
                        Reset Filters
                      </button>
                    )}
                    <Link to="/chargers?new=1" className="btn-secondary !text-xs">
                      <Plus className="w-3.5 h-3.5" /> Add a Charger
                    </Link>
                  </div>
                }
              />
            ) : (
              chargers.map((c) => (
                <ChargerCard
                  key={c.id}
                  charger={c}
                  isOwner={Boolean(user?.id && c.owner_id === user.id)}
                  selected={selectedCharger?.id === c.id}
                  onSelect={(ch) => setSelectedCharger(ch)}
                  onRequest={handleRequestClick}
                  onShowRoute={handleShowRoute}
                />
              ))
            )}
          </div>
        )}

        {viewMode !== 'list' && (
          <div className={`${viewMode === 'split' ? 'lg:col-span-7 h-[580px]' : 'h-[620px]'}`}>
            <ChargerMap
              center={coords}
              locationLabel={locationLabel}
              locationSource={locationSource}
              radiusKm={showAll ? 10 : Number(filters.radius)}
              showAll={showAll}
              chargers={chargers}
              currentUserId={user?.id || null}
              selectedId={selectedCharger?.id}
              onSelect={(ch) => setSelectedCharger(ch)}
              onRequest={handleRequestClick}
              onShowRoute={handleShowRoute}
              onSearchArea={handleSearchThisArea}
              onRecenter={handleDetectLocation}
              locating={locating}
              updating={loading}
              route={route}
            />
          </div>
        )}
      </div>

      <BorrowRequestModal
        open={Boolean(requestTarget)}
        onClose={() => setRequestTarget(null)}
        charger={requestTarget}
        onSubmitted={() => {
          fetchNearby();
        }}
      />
    </div>
  );

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-[#F8FAFC]">
        <PublicNavbar />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">{content}</div>
      </div>
    );
  }
  return content;
}
