import React, { useEffect, useRef, useState } from 'react';
import { StyleSheet, Switch, Text, TouchableOpacity, View } from 'react-native';
import MapView, { Marker } from 'react-native-maps';
import * as Location from 'expo-location';
import { Ionicons } from '@expo/vector-icons';
import { chargerService } from '../services/chargerService';
import { geoService } from '../services/geoService';
import { getSavedLocation, saveLocation } from '../services/api';
import { useToast } from '../context/ToastContext';
import { COLORS } from '../theme/colors';
import {
  CONNECTOR_TYPES,
  DEFAULT_MAP_CENTER,
  DEVICE_TYPES,
  SHARING_TYPES,
} from '../utils/constants';
import { extractErrorMessage } from '../utils/formatters';
import { Button, ErrorBanner, Input, ModalShell } from './UI';

export function ChargerFormModal({ visible, initialData, onClose, onSaved }) {
  const toast = useToast();
  const mapRef = useRef(null);

  const [title, setTitle] = useState('');
  const [deviceType, setDeviceType] = useState('power_bank');
  const [connectors, setConnectors] = useState(['usb_c']);
  const [wattage, setWattage] = useState('20');
  const [latitude, setLatitude] = useState(DEFAULT_MAP_CENTER.lat);
  const [longitude, setLongitude] = useState(DEFAULT_MAP_CENTER.lng);
  const [areaLabel, setAreaLabel] = useState('');
  const [meetingInstructions, setMeetingInstructions] = useState('');
  const [showMore, setShowMore] = useState(false);
  const [capacityMah, setCapacityMah] = useState('');
  const [sharingType, setSharingType] = useState('free');
  const [priceAmount, setPriceAmount] = useState('0');
  const [cableIncluded, setCableIncluded] = useState(true);
  const [availableHours, setAvailableHours] = useState('09:00 - 21:00');
  const [notes, setNotes] = useState('');

  const [areaSearch, setAreaSearch] = useState('');
  const [areaResults, setAreaResults] = useState([]);
  const [locating, setLocating] = useState(false);
  const [searching, setSearching] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!visible) return;
    setError('');
    setAreaSearch('');
    setAreaResults([]);
    if (initialData) {
      setTitle(initialData.title || '');
      setDeviceType(initialData.device_type || 'power_bank');
      setConnectors(initialData.connector_types || ['usb_c']);
      setWattage(String(initialData.wattage ?? 20));
      setLatitude(initialData.location?.lat ?? DEFAULT_MAP_CENTER.lat);
      setLongitude(initialData.location?.lng ?? DEFAULT_MAP_CENTER.lng);
      setAreaLabel(initialData.area_label || '');
      setMeetingInstructions(initialData.meeting_instructions || '');
      setCapacityMah(initialData.capacity_mah ? String(initialData.capacity_mah) : '');
      setSharingType(initialData.sharing_type || 'free');
      setPriceAmount(String(initialData.price_amount ?? 0));
      setCableIncluded(Boolean(initialData.cable_included));
      setAvailableHours(initialData.available_hours || '09:00 - 21:00');
      setNotes(initialData.notes || '');
      setShowMore(initialData.sharing_type !== 'free' || Boolean(initialData.capacity_mah));
    } else {
      setTitle('');
      setDeviceType('power_bank');
      setConnectors(['usb_c']);
      setWattage('20');
      setMeetingInstructions('');
      setCapacityMah('');
      setSharingType('free');
      setPriceAmount('0');
      setCableIncluded(true);
      setAvailableHours('09:00 - 21:00');
      setNotes('');
      setShowMore(false);
      getSavedLocation().then((saved) => {
        if (saved?.lat != null && saved?.lng != null) {
          setLatitude(saved.lat);
          setLongitude(saved.lng);
          setAreaLabel(saved.label || '');
          mapRef.current?.animateToRegion(
            { latitude: saved.lat, longitude: saved.lng, latitudeDelta: 0.02, longitudeDelta: 0.02 },
            300
          );
        } else {
          setAreaLabel('');
        }
      });
    }
  }, [visible, initialData]);

  const toggleConnector = (val) => {
    setConnectors((prev) => {
      if (prev.includes(val)) return prev.length === 1 ? prev : prev.filter((c) => c !== val);
      return [...prev, val];
    });
  };

  const movePin = async (lat, lng, knownArea = null) => {
    const cLat = Number(Number(lat).toFixed(6));
    const cLng = Number(Number(lng).toFixed(6));
    setLatitude(cLat);
    setLongitude(cLng);
    mapRef.current?.animateToRegion(
      { latitude: cLat, longitude: cLng, latitudeDelta: 0.015, longitudeDelta: 0.015 },
      350
    );
    if (knownArea) {
      setAreaLabel(knownArea);
      return;
    }
    try {
      const rev = await geoService.reverse(cLat, cLng);
      if (rev?.area_label) setAreaLabel(rev.area_label);
    } catch {
      // allow manual entry
    }
  };

  const useMyLocation = async () => {
    setLocating(true);
    try {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status === 'granted') {
        const pos = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced });
        await movePin(pos.coords.latitude, pos.coords.longitude);
        toast.success('Pin moved to your current location!');
        return;
      }
      const ip = await geoService.ipLocate();
      if (ip?.lat != null && ip?.lng != null) {
        await movePin(ip.lat, ip.lng, ip.area_label || null);
        toast.info('Moved pin to approximate city — tap map to adjust.');
        return;
      }
      toast.error('Allow location access or search your area below.');
    } catch {
      toast.error('Could not detect GPS. Tap the map or search an area.');
    } finally {
      setLocating(false);
    }
  };

  const searchArea = async () => {
    if (areaSearch.trim().length < 2) return;
    setSearching(true);
    try {
      const res = await geoService.search(areaSearch.trim(), 4);
      setAreaResults(res.results || []);
    } catch {
      toast.error('Area search failed.');
    } finally {
      setSearching(false);
    }
  };

  const submit = async () => {
    setError('');
    if (title.trim().length < 3) return setError('Enter a title (at least 3 characters).');
    if (areaLabel.trim().length < 2) return setError('Enter a public area label.');
    if (meetingInstructions.trim().length < 4) return setError('Add short private pickup instructions.');

    const payload = {
      title: title.trim(),
      device_type: deviceType,
      connector_types: connectors,
      wattage: Math.max(5, Math.min(300, Number(wattage) || 20)),
      capacity_mah: capacityMah.trim() ? Number(capacityMah) : null,
      cable_included: cableIncluded,
      sharing_type: sharingType,
      price_amount: sharingType === 'free' ? 0 : Number(priceAmount) || 0,
      available_hours: availableHours.trim() || '09:00 - 21:00',
      latitude,
      longitude,
      area_label: areaLabel.trim(),
      meeting_instructions: meetingInstructions.trim(),
      notes: notes.trim(),
    };

    setSubmitting(true);
    try {
      if (initialData?.id) {
        await chargerService.update(initialData.id, payload);
        toast.success('Recharge point updated.');
      } else {
        await chargerService.create(payload);
        await saveLocation({ lat: latitude, lng: longitude, label: areaLabel.trim(), source: 'map' });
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
    <ModalShell
      visible={visible}
      onClose={onClose}
      title={initialData ? 'Edit Recharge Point' : 'Create a Recharge Point'}
      subtitle="Exact meeting note stays hidden until you approve."
    >
      <ErrorBanner message={error} />

      <Text style={styles.stepTitle}>1. What are you sharing?</Text>
      <Input
        label="Title *"
        placeholder="e.g., Anker 20,000mAh 65W Power Bank"
        value={title}
        onChangeText={setTitle}
      />
      <Text style={styles.fieldLabel}>Device Type</Text>
      <View style={styles.chipRow}>
        {DEVICE_TYPES.map((d) => (
          <TouchableOpacity
            key={d.value}
            onPress={() => setDeviceType(d.value)}
            style={[styles.chip, deviceType === d.value && styles.chipActive]}
          >
            <Text style={[styles.chipText, deviceType === d.value && styles.chipTextActive]}>{d.label}</Text>
          </TouchableOpacity>
        ))}
      </View>

      <Text style={styles.fieldLabel}>Connectors *</Text>
      <View style={styles.chipRow}>
        {CONNECTOR_TYPES.map((c) => {
          const active = connectors.includes(c.value);
          return (
            <TouchableOpacity
              key={c.value}
              onPress={() => toggleConnector(c.value)}
              style={[styles.chip, active && styles.chipActive]}
            >
              <Text style={[styles.chipText, active && styles.chipTextActive]}>{c.label}</Text>
            </TouchableOpacity>
          );
        })}
      </View>

      <Input label="Max Wattage (W) *" keyboardType="number-pad" value={wattage} onChangeText={setWattage} />

      <View style={styles.stepHeader}>
        <Text style={styles.stepTitle}>2. Where is it?</Text>
        <Button small variant="secondary" title={locating ? 'Locating...' : 'Use My Location'} icon="locate-outline" loading={locating} onPress={useMyLocation} />
      </View>

      <View style={styles.searchRow}>
        <View style={{ flex: 1 }}>
          <Input placeholder="Search area (e.g., Thandalam, Chennai)" value={areaSearch} onChangeText={setAreaSearch} style={{ marginBottom: 0 }} />
        </View>
        <Button small variant="dark" title={searching ? '...' : 'Find'} onPress={searchArea} />
      </View>

      {areaResults.length > 0 ? (
        <View style={styles.resultsBox}>
          {areaResults.map((r, i) => (
            <TouchableOpacity
              key={i}
              style={styles.resultItem}
              onPress={() => {
                movePin(r.lat, r.lng, r.area_label || r.label);
                setAreaSearch(r.area_label || r.label);
                setAreaResults([]);
              }}
            >
              <Text style={styles.resultTitle}>{r.area_label}</Text>
              <Text style={styles.resultSub} numberOfLines={1}>{r.label}</Text>
            </TouchableOpacity>
          ))}
        </View>
      ) : null}

      <View style={styles.mapBox}>
        <MapView
          ref={mapRef}
          style={StyleSheet.absoluteFillObject}
          initialRegion={{ latitude, longitude, latitudeDelta: 0.02, longitudeDelta: 0.02 }}
          onPress={(e) => movePin(e.nativeEvent.coordinate.latitude, e.nativeEvent.coordinate.longitude)}
        >
          <Marker
            coordinate={{ latitude, longitude }}
            draggable
            pinColor={COLORS.primary}
            onDragEnd={(e) => movePin(e.nativeEvent.coordinate.latitude, e.nativeEvent.coordinate.longitude)}
          />
        </MapView>
      </View>
      <Text style={styles.hint}>Tap anywhere on the map or drag the pin. Public map shows approximate area only.</Text>

      <Input label="Public Area Label *" placeholder="e.g., Central Library Gate / Thandalam" value={areaLabel} onChangeText={setAreaLabel} />

      <Text style={styles.stepTitle}>3. Private Pickup Instructions *</Text>
      <Input
        placeholder="e.g., Counter 2 near entrance. Show your 4-digit Pickup PIN."
        value={meetingInstructions}
        onChangeText={setMeetingInstructions}
        multiline
      />

      <TouchableOpacity style={styles.moreToggle} onPress={() => setShowMore((v) => !v)}>
        <Text style={styles.moreText}>
          More Options (Optional) · {sharingType === 'free' ? 'Free' : sharingType}
        </Text>
        <Ionicons name={showMore ? 'chevron-up' : 'chevron-down'} size={18} color={COLORS.slate600} />
      </TouchableOpacity>

      {showMore ? (
        <View style={styles.moreBox}>
          <Input label="Capacity (mAh)" keyboardType="number-pad" placeholder="e.g., 20000" value={capacityMah} onChangeText={setCapacityMah} />
          <Text style={styles.fieldLabel}>Sharing Terms</Text>
          <View style={styles.chipRow}>
            {SHARING_TYPES.map((s) => (
              <TouchableOpacity
                key={s.value}
                onPress={() => setSharingType(s.value)}
                style={[styles.chip, sharingType === s.value && styles.chipActive]}
              >
                <Text style={[styles.chipText, sharingType === s.value && styles.chipTextActive]}>{s.label}</Text>
              </TouchableOpacity>
            ))}
          </View>
          {sharingType !== 'free' ? (
            <Input
              label={sharingType === 'deposit' ? 'Refundable Deposit ($)' : 'Hourly Fee ($)'}
              keyboardType="decimal-pad"
              value={priceAmount}
              onChangeText={setPriceAmount}
            />
          ) : null}
          <Input label="Available Hours" value={availableHours} onChangeText={setAvailableHours} />
          <View style={styles.switchRow}>
            <Text style={styles.switchLabel}>Charging cable included</Text>
            <Switch value={cableIncluded} onValueChange={setCableIncluded} trackColor={{ true: COLORS.primary }} />
          </View>
          <Input label="Lending Notes" placeholder="e.g., Keep inside reading room" value={notes} onChangeText={setNotes} />
        </View>
      ) : null}

      <Button
        title={initialData ? 'Save Changes' : 'Publish Recharge Point'}
        onPress={submit}
        loading={submitting}
        icon="flash"
        style={{ marginTop: 10 }}
      />
    </ModalShell>
  );
}

const styles = StyleSheet.create({
  stepTitle: {
    fontSize: 12,
    fontWeight: '800',
    color: COLORS.primaryDark,
    textTransform: 'uppercase',
    letterSpacing: 0.7,
    marginTop: 6,
    marginBottom: 8,
  },
  stepHeader: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginTop: 8, marginBottom: 8 },
  fieldLabel: { fontSize: 12, fontWeight: '700', color: COLORS.slate700, marginBottom: 6 },
  chipRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 7, marginBottom: 12 },
  chip: {
    borderWidth: 1,
    borderColor: COLORS.slate200,
    backgroundColor: COLORS.white,
    borderRadius: 10,
    paddingHorizontal: 10,
    paddingVertical: 7,
  },
  chipActive: { backgroundColor: COLORS.primarySoft, borderColor: COLORS.primary },
  chipText: { fontSize: 12, fontWeight: '600', color: COLORS.slate600 },
  chipTextActive: { color: COLORS.primaryDark, fontWeight: '700' },
  searchRow: { flexDirection: 'row', gap: 8, alignItems: 'flex-start', marginBottom: 8 },
  resultsBox: {
    borderWidth: 1,
    borderColor: COLORS.slate200,
    borderRadius: 12,
    overflow: 'hidden',
    marginBottom: 10,
  },
  resultItem: { padding: 10, borderBottomWidth: 1, borderBottomColor: COLORS.slate100, backgroundColor: COLORS.white },
  resultTitle: { fontSize: 12.5, fontWeight: '700', color: COLORS.slate900 },
  resultSub: { fontSize: 11, color: COLORS.slate500 },
  mapBox: { height: 190, borderRadius: 14, overflow: 'hidden', borderWidth: 1, borderColor: COLORS.slate200 },
  hint: { fontSize: 11, color: COLORS.slate500, marginTop: 5, marginBottom: 12 },
  moreToggle: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: COLORS.slate100,
    borderRadius: 12,
    paddingHorizontal: 13,
    paddingVertical: 11,
    marginBottom: 10,
  },
  moreText: { fontSize: 12.5, fontWeight: '700', color: COLORS.slate700 },
  moreBox: { backgroundColor: COLORS.bg, borderRadius: 12, padding: 12, marginBottom: 10, borderWidth: 1, borderColor: COLORS.slate200 },
  switchRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 },
  switchLabel: { fontSize: 13, fontWeight: '600', color: COLORS.slate700 },
});
