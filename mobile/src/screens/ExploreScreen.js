import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  FlatList,
  ScrollView,
  StyleSheet,
  Switch,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from 'react-native';
import MapView, { Circle, Marker, Polyline } from 'react-native-maps';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { useDeviceLocation } from '../hooks/useDeviceLocation';
import { chargerService } from '../services/chargerService';
import { geoService } from '../services/geoService';
import { ChargerCard } from '../components/ChargerCard';
import { BorrowRequestModal } from '../components/BorrowRequestModal';
import { Button, EmptyState, ErrorBanner, ModalShell } from '../components/UI';
import { COLORS } from '../theme/colors';
import { CONNECTOR_TYPES, DEVICE_TYPES, RADIUS_OPTIONS, SHARING_TYPES } from '../utils/constants';
import { extractErrorMessage } from '../utils/formatters';

export function ExploreScreen({ navigation }) {
  const { user } = useAuth();
  const toast = useToast();
  const mapRef = useRef(null);

  const {
    coords,
    label: locationLabel,
    source: locationSource,
    locating,
    error: geoError,
    requestCurrentLocation,
    setManualLocation,
  } = useDeviceLocation({ autoDetect: true });

  const [chargers, setChargers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [viewMode, setViewMode] = useState('split'); // 'split' | 'map' | 'list'
  const [selectedId, setSelectedId] = useState(null);
  const [requestTarget, setRequestTarget] = useState(null);
  const [route, setRoute] = useState(null);

  // Search
  const [query, setQuery] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [searching, setSearching] = useState(false);

  // Filters
  const [filterOpen, setFilterOpen] = useState(false);
  const [radius, setRadius] = useState(10); // number | 'all'
  const [connector, setConnector] = useState('');
  const [deviceType, setDeviceType] = useState('');
  const [sharingType, setSharingType] = useState('');
  const [availableOnly, setAvailableOnly] = useState(true);

  const showAll = radius === 'all';

  const fetchNearby = useCallback(async () => {
    setError('');
    setLoading(true);
    try {
      const data = await chargerService.listNearby({
        lat: coords.lat,
        lng: coords.lng,
        radius_km: showAll ? 50 : Number(radius),
        all_locations: showAll ? true : undefined,
        connector_type: connector || undefined,
        device_type: deviceType || undefined,
        sharing_type: sharingType || undefined,
        status: availableOnly ? 'available' : 'all',
      });
      setChargers(data);
    } catch (err) {
      setError(extractErrorMessage(err, 'Could not load nearby chargers.'));
    } finally {
      setLoading(false);
    }
  }, [coords.lat, coords.lng, radius, showAll, connector, deviceType, sharingType, availableOnly]);

  useEffect(() => {
    fetchNearby();
  }, [fetchNearby]);

  // Center map smoothly when coordinates or radius change
  useEffect(() => {
    if (!mapRef.current) return;
    if (showAll && chargers.length > 0) {
      const pts = [
        { latitude: coords.lat, longitude: coords.lng },
        ...chargers.map((c) => ({ latitude: c.location.lat, longitude: c.location.lng })),
      ];
      mapRef.current.fitToCoordinates(pts, {
        edgePadding: { top: 60, right: 50, bottom: 60, left: 50 },
        animated: true,
      });
      return;
    }
    const rKm = showAll ? 50 : Number(radius);
    const delta = Math.max(0.015, (rKm / 111) * 2.6);
    mapRef.current.animateToRegion(
      {
        latitude: coords.lat,
        longitude: coords.lng,
        latitudeDelta: delta,
        longitudeDelta: delta,
      },
      400
    );
  }, [coords.lat, coords.lng, radius, showAll, chargers.length]);

  const handleSearch = async () => {
    if (query.trim().length < 2) return;
    setSearching(true);
    try {
      const res = await geoService.search(query.trim(), 5);
      setSuggestions(res.results || []);
      if (!res.results?.length) toast.info('No matching places found.');
    } catch {
      toast.error('Area lookup failed.');
    } finally {
      setSearching(false);
    }
  };

  const pickPlace = (item) => {
    setManualLocation(item.lat, item.lng, item.area_label || item.label, 'search');
    setQuery(item.area_label || item.label);
    setSuggestions([]);
    setRoute(null);
    if (showAll) setRadius(10);
  };

  const handleShowRoute = async (charger) => {
    setSelectedId(charger.id);
    try {
      const data = await geoService.route({
        fromLat: coords.lat,
        fromLng: coords.lng,
        chargerId: charger.id,
      });
      setRoute(data);
      if (viewMode === 'list') setViewMode('split');
    } catch {
      toast.error('Could not fetch walking route.');
    }
  };

  const resetFilters = () => {
    setRadius(10);
    setConnector('');
    setDeviceType('');
    setSharingType('');
    setAvailableOnly(true);
  };

  const activeFilterCount = [connector, deviceType, sharingType, !availableOnly].filter(Boolean).length;

  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      {/* Top Location & Search Header */}
      <View style={styles.topPanel}>
        <View style={styles.titleRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.title}>Explore Power</Text>
            <Text style={styles.locBadge} numberOfLines={1}>
              <Ionicons name="location" size={12} color={locationSource === 'gps' ? COLORS.primaryDark : COLORS.amberText} />{' '}
              {locationSource === 'gps' ? 'Live GPS' : locationSource === 'network' ? 'Approx.' : 'Area'}: {locationLabel}
            </Text>
          </View>
          <View style={styles.modeToggle}>
            {['split', 'map', 'list'].map((m) => (
              <TouchableOpacity
                key={m}
                onPress={() => setViewMode(m)}
                style={[styles.modeBtn, viewMode === m && styles.modeBtnActive]}
              >
                <Text style={[styles.modeText, viewMode === m && styles.modeTextActive]}>
                  {m === 'split' ? 'Both' : m[0].toUpperCase() + m.slice(1)}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

        <View style={styles.searchRow}>
          <View style={styles.searchInputWrap}>
            <Ionicons name="search" size={16} color={COLORS.slate400} />
            <TextInput
              style={styles.searchInput}
              placeholder="Search area or city..."
              placeholderTextColor={COLORS.slate400}
              value={query}
              onChangeText={setQuery}
              onSubmitEditing={handleSearch}
              returnKeyType="search"
            />
            {query ? (
              <TouchableOpacity onPress={() => { setQuery(''); setSuggestions([]); }}>
                <Ionicons name="close-circle" size={17} color={COLORS.slate400} />
              </TouchableOpacity>
            ) : null}
          </View>
          <TouchableOpacity onPress={handleSearch} style={styles.iconBtn} disabled={searching}>
            <Ionicons name="arrow-forward" size={18} color={COLORS.white} />
          </TouchableOpacity>
          <TouchableOpacity onPress={() => setFilterOpen(true)} style={[styles.filterBtn, activeFilterCount > 0 && styles.filterBtnActive]}>
            <Ionicons name="options-outline" size={17} color={activeFilterCount > 0 ? COLORS.primaryDark : COLORS.slate700} />
            {activeFilterCount > 0 ? <Text style={styles.filterCount}>{activeFilterCount}</Text> : null}
          </TouchableOpacity>
        </View>

        {suggestions.length > 0 ? (
          <View style={styles.suggestions}>
            {suggestions.map((s, idx) => (
              <TouchableOpacity key={idx} onPress={() => pickPlace(s)} style={styles.suggestionItem}>
                <Text style={styles.sugTitle}>{s.area_label}</Text>
                <Text style={styles.sugSub} numberOfLines={1}>{s.label}</Text>
              </TouchableOpacity>
            ))}
          </View>
        ) : null}

        {/* Radius Quick Pills */}
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.radiusRow}>
          {RADIUS_OPTIONS.map((r) => {
            const active = radius === r.value;
            return (
              <TouchableOpacity
                key={String(r.value)}
                onPress={() => { setRadius(r.value); setRoute(null); }}
                style={[styles.radPill, active && styles.radPillActive]}
              >
                <Text style={[styles.radText, active && styles.radTextActive]}>{r.label}</Text>
              </TouchableOpacity>
            );
          })}
        </ScrollView>

        {geoError ? <Text style={styles.geoWarn}>{geoError}</Text> : null}
      </View>

      {error ? (
        <View style={{ paddingHorizontal: 14, paddingTop: 10 }}>
          <ErrorBanner message={error} onRetry={fetchNearby} />
        </View>
      ) : null}

      {/* Interactive Map */}
      {viewMode !== 'list' ? (
        <View style={viewMode === 'map' ? styles.mapFull : styles.mapSplit}>
          <MapView
            ref={mapRef}
            style={StyleSheet.absoluteFillObject}
            initialRegion={{
              latitude: coords.lat,
              longitude: coords.lng,
              latitudeDelta: 0.14,
              longitudeDelta: 0.14,
            }}
          >
            {!showAll ? (
              <Circle
                center={{ latitude: coords.lat, longitude: coords.lng }}
                radius={Number(radius) * 1000}
                strokeColor="rgba(16,185,129,0.75)"
                fillColor="rgba(16,185,129,0.08)"
                strokeWidth={1.5}
              />
            ) : null}

            <Marker
              coordinate={{ latitude: coords.lat, longitude: coords.lng }}
              title={locationSource === 'gps' ? 'Your Live Location' : 'Search Location'}
              description={locationLabel}
              pinColor="#2563EB"
            />

            {chargers.map((c) => {
              const isOwner = Boolean(user?.id && c.owner_id === user.id);
              return (
                <Marker
                  key={c.id}
                  coordinate={{ latitude: c.location.lat, longitude: c.location.lng }}
                  title={c.title}
                  description={`${c.area_label} (approx.) · ${c.wattage}W`}
                  pinColor={isOwner ? COLORS.sky : c.status === 'available' ? COLORS.primary : COLORS.amber}
                  onPress={() => setSelectedId(c.id)}
                />
              );
            })}

            {route?.geometry?.length > 1 ? (
              <Polyline
                coordinates={route.geometry.map(([latitude, longitude]) => ({ latitude, longitude }))}
                strokeColor={COLORS.sky}
                strokeWidth={4}
              />
            ) : null}
          </MapView>

          {route ? (
            <View style={styles.routeBadge}>
              <Ionicons name="walk" size={14} color={COLORS.sky} />
              <Text style={styles.routeText}>
                {route.distance_km} km · ~{route.duration_minutes} min ({route.destination_is_exact ? 'Exact' : 'Approx.'})
              </Text>
              <TouchableOpacity onPress={() => setRoute(null)}>
                <Ionicons name="close" size={14} color={COLORS.slate500} />
              </TouchableOpacity>
            </View>
          ) : null}

          <TouchableOpacity
            onPress={() => { setRoute(null); requestCurrentLocation(); }}
            disabled={locating}
            style={styles.gpsFab}
          >
            <Ionicons name="locate" size={22} color={locating ? COLORS.primary : COLORS.slate800} />
          </TouchableOpacity>

          {loading ? (
            <View style={styles.loadingPill}>
              <Text style={styles.loadingPillText}>Updating...</Text>
            </View>
          ) : null}
        </View>
      ) : null}

      {/* Charger Cards List */}
      {viewMode !== 'map' ? (
        <FlatList
          style={{ flex: 1 }}
          data={chargers}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.listContent}
          ListHeaderComponent={
            <Text style={styles.countText}>
              {chargers.length} charging {chargers.length === 1 ? 'point' : 'points'} {showAll ? '(nearest first)' : `within ${radius} km`}
            </Text>
          }
          renderItem={({ item }) => (
            <View style={{ marginBottom: 10 }}>
              <ChargerCard
                charger={item}
                isOwner={Boolean(user?.id && item.owner_id === user.id)}
                selected={selectedId === item.id}
                onPress={(ch) => {
                  setSelectedId(ch.id);
                  mapRef.current?.animateToRegion(
                    { latitude: ch.location.lat, longitude: ch.location.lng, latitudeDelta: 0.025, longitudeDelta: 0.025 },
                    350
                  );
                }}
                onShowRoute={handleShowRoute}
                onRequest={(ch) => setRequestTarget(ch)}
              />
            </View>
          )}
          ListEmptyComponent={
            !loading ? (
              <EmptyState
                title={showAll ? 'No chargers match filters' : `No chargers within ${radius} km`}
                description="View all available charging points sorted nearest first, or publish your own."
                action={
                  <View style={{ flexDirection: 'row', gap: 8 }}>
                    {!showAll ? (
                      <Button small title="Show All" icon="globe-outline" onPress={() => setRadius('all')} />
                    ) : null}
                    <Button small variant="secondary" title="Add Charger" icon="add" onPress={() => navigation.navigate('Chargers', { openCreate: true })} />
                  </View>
                }
              />
            ) : null
          }
        />
      ) : null}

      {/* Filters Modal */}
      <ModalShell visible={filterOpen} onClose={() => setFilterOpen(false)} title="Filter Charging Points">
        <Text style={styles.fLabel}>Connector</Text>
        <View style={styles.fWrap}>
          <TouchableOpacity onPress={() => setConnector('')} style={[styles.fChip, !connector && styles.fChipActive]}>
            <Text style={[styles.fChipText, !connector && styles.fChipTextActive]}>All</Text>
          </TouchableOpacity>
          {CONNECTOR_TYPES.map((c) => (
            <TouchableOpacity key={c.value} onPress={() => setConnector(c.value)} style={[styles.fChip, connector === c.value && styles.fChipActive]}>
              <Text style={[styles.fChipText, connector === c.value && styles.fChipTextActive]}>{c.label}</Text>
            </TouchableOpacity>
          ))}
        </View>

        <Text style={styles.fLabel}>Device Type</Text>
        <View style={styles.fWrap}>
          <TouchableOpacity onPress={() => setDeviceType('')} style={[styles.fChip, !deviceType && styles.fChipActive]}>
            <Text style={[styles.fChipText, !deviceType && styles.fChipTextActive]}>All</Text>
          </TouchableOpacity>
          {DEVICE_TYPES.map((d) => (
            <TouchableOpacity key={d.value} onPress={() => setDeviceType(d.value)} style={[styles.fChip, deviceType === d.value && styles.fChipActive]}>
              <Text style={[styles.fChipText, deviceType === d.value && styles.fChipTextActive]}>{d.label}</Text>
            </TouchableOpacity>
          ))}
        </View>

        <Text style={styles.fLabel}>Sharing Terms</Text>
        <View style={styles.fWrap}>
          <TouchableOpacity onPress={() => setSharingType('')} style={[styles.fChip, !sharingType && styles.fChipActive]}>
            <Text style={[styles.fChipText, !sharingType && styles.fChipTextActive]}>All</Text>
          </TouchableOpacity>
          {SHARING_TYPES.map((s) => (
            <TouchableOpacity key={s.value} onPress={() => setSharingType(s.value)} style={[styles.fChip, sharingType === s.value && styles.fChipActive]}>
              <Text style={[styles.fChipText, sharingType === s.value && styles.fChipTextActive]}>{s.label}</Text>
            </TouchableOpacity>
          ))}
        </View>

        <View style={styles.switchRow}>
          <Text style={styles.switchLbl}>Available Now only</Text>
          <Switch value={availableOnly} onValueChange={setAvailableOnly} trackColor={{ true: COLORS.primary }} />
        </View>

        <View style={{ flexDirection: 'row', gap: 10, marginTop: 10 }}>
          <Button variant="secondary" title="Reset" onPress={resetFilters} style={{ flex: 1 }} />
          <Button title="Apply Filters" onPress={() => setFilterOpen(false)} style={{ flex: 1 }} />
        </View>
      </ModalShell>

      <BorrowRequestModal
        visible={Boolean(requestTarget)}
        charger={requestTarget}
        onClose={() => setRequestTarget(null)}
        onSubmitted={fetchNearby}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  topPanel: { backgroundColor: COLORS.white, paddingHorizontal: 14, paddingTop: 10, paddingBottom: 10, borderBottomWidth: 1, borderBottomColor: COLORS.slate200, zIndex: 20 },
  titleRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 },
  title: { fontSize: 20, fontWeight: '800', color: COLORS.slate900 },
  locBadge: { fontSize: 11.5, fontWeight: '600', color: COLORS.slate600, marginTop: 1 },
  modeToggle: { flexDirection: 'row', backgroundColor: COLORS.slate100, borderRadius: 10, padding: 2 },
  modeBtn: { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 8 },
  modeBtnActive: { backgroundColor: COLORS.primary },
  modeText: { fontSize: 11.5, fontWeight: '700', color: COLORS.slate600 },
  modeTextActive: { color: COLORS.white },
  searchRow: { flexDirection: 'row', alignItems: 'center', gap: 7 },
  searchInputWrap: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: COLORS.bg,
    borderWidth: 1,
    borderColor: COLORS.slate200,
    borderRadius: 12,
    paddingHorizontal: 10,
    height: 40,
  },
  searchInput: { flex: 1, fontSize: 13.5, color: COLORS.slate900 },
  iconBtn: { width: 40, height: 40, borderRadius: 12, backgroundColor: COLORS.slate900, alignItems: 'center', justifyContent: 'center' },
  filterBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    paddingHorizontal: 11,
    height: 40,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: COLORS.slate200,
    backgroundColor: COLORS.white,
  },
  filterBtnActive: { backgroundColor: COLORS.primarySoft, borderColor: COLORS.primary },
  filterCount: { fontSize: 11.5, fontWeight: '800', color: COLORS.primaryDark },
  suggestions: { borderWidth: 1, borderColor: COLORS.slate200, borderRadius: 12, backgroundColor: COLORS.white, marginTop: 6, overflow: 'hidden' },
  suggestionItem: { padding: 10, borderBottomWidth: 1, borderBottomColor: COLORS.slate100 },
  sugTitle: { fontSize: 12.5, fontWeight: '700', color: COLORS.slate900 },
  sugSub: { fontSize: 11, color: COLORS.slate500 },
  radiusRow: { gap: 6, paddingTop: 9 },
  radPill: { borderWidth: 1, borderColor: COLORS.slate200, borderRadius: 99, paddingHorizontal: 11, paddingVertical: 5, backgroundColor: COLORS.white },
  radPillActive: { backgroundColor: COLORS.slate900, borderColor: COLORS.slate900 },
  radText: { fontSize: 11.5, fontWeight: '700', color: COLORS.slate600 },
  radTextActive: { color: COLORS.white },
  geoWarn: { fontSize: 11, color: COLORS.amberText, marginTop: 7 },
  mapSplit: { height: 260, borderBottomWidth: 1, borderBottomColor: COLORS.slate200 },
  mapFull: { flex: 1 },
  routeBadge: {
    position: 'absolute',
    bottom: 12,
    left: 12,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: 'rgba(255,255,255,0.95)',
    borderRadius: 12,
    paddingHorizontal: 11,
    paddingVertical: 7,
    borderWidth: 1,
    borderColor: COLORS.slate200,
  },
  routeText: { fontSize: 11.5, fontWeight: '700', color: COLORS.slate800 },
  gpsFab: {
    position: 'absolute',
    right: 12,
    bottom: 12,
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: COLORS.white,
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 1,
    borderColor: COLORS.slate200,
    elevation: 4,
    shadowColor: '#0F172A',
    shadowOpacity: 0.16,
    shadowRadius: 6,
    shadowOffset: { width: 0, height: 2 },
  },
  loadingPill: {
    position: 'absolute',
    top: 10,
    right: 12,
    backgroundColor: 'rgba(255,255,255,0.92)',
    borderRadius: 99,
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderWidth: 1,
    borderColor: COLORS.slate200,
  },
  loadingPillText: { fontSize: 11, fontWeight: '700', color: COLORS.slate600 },
  listContent: { padding: 14, paddingBottom: 24 },
  countText: { fontSize: 12, fontWeight: '700', color: COLORS.slate500, marginBottom: 10 },
  fLabel: { fontSize: 12, fontWeight: '800', color: COLORS.slate700, marginBottom: 7, marginTop: 6 },
  fWrap: { flexDirection: 'row', flexWrap: 'wrap', gap: 7, marginBottom: 10 },
  fChip: { borderWidth: 1, borderColor: COLORS.slate200, borderRadius: 10, paddingHorizontal: 11, paddingVertical: 7 },
  fChipActive: { backgroundColor: COLORS.primarySoft, borderColor: COLORS.primary },
  fChipText: { fontSize: 12, fontWeight: '600', color: COLORS.slate600 },
  fChipTextActive: { color: COLORS.primaryDark, fontWeight: '700' },
  switchRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginVertical: 10 },
  switchLbl: { fontSize: 14, fontWeight: '700', color: COLORS.slate800 },
});
