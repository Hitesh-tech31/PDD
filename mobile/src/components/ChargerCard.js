import React from 'react';
import { StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS } from '../theme/colors';
import { CONNECTOR_TYPES, DEVICE_TYPES, labelFor } from '../utils/constants';
import { formatDistance, formatSharingLabel } from '../utils/formatters';
import { Button, Card, StatusBadge } from './UI';

export function ChargerCard({
  charger,
  isOwner = false,
  selected = false,
  onPress,
  onRequest,
  onShowRoute,
  footer,
}) {
  return (
    <TouchableOpacity activeOpacity={0.9} onPress={() => onPress?.(charger)} disabled={!onPress}>
      <Card style={[selected && styles.selected]}>
        <View style={styles.topRow}>
          <View style={{ flex: 1, paddingRight: 10 }}>
            <View style={styles.badgeRow}>
              <StatusBadge status={charger.status} />
              {isOwner ? (
                <View style={styles.ownerPill}>
                  <Text style={styles.ownerText}>Your Listing</Text>
                </View>
              ) : null}
              <Text style={styles.typeLabel}>{labelFor(DEVICE_TYPES, charger.device_type)}</Text>
            </View>
            <Text style={styles.title} numberOfLines={1}>{charger.title}</Text>
            <View style={styles.locRow}>
              <Ionicons name="location-outline" size={13} color={COLORS.primaryDark} />
              <Text style={styles.locText} numberOfLines={1}>
                {charger.area_label}
                {!charger.location?.is_exact ? ' · approx.' : ''}
              </Text>
            </View>
          </View>
          <View style={{ alignItems: 'flex-end' }}>
            <Text style={styles.price}>{formatSharingLabel(charger.sharing_type, charger.price_amount)}</Text>
            {charger.distance_km != null ? (
              <Text style={styles.dist}>
                {formatDistance(charger.distance_km)} · {charger.walking_eta_minutes || 1}m
              </Text>
            ) : null}
          </View>
        </View>

        <View style={styles.chips}>
          <View style={styles.chipStrong}>
            <Ionicons name="flash" size={12} color={COLORS.amber} />
            <Text style={styles.chipStrongText}>{charger.wattage}W</Text>
          </View>
          {charger.capacity_mah ? (
            <View style={styles.chip}>
              <Text style={styles.chipText}>{charger.capacity_mah.toLocaleString()} mAh</Text>
            </View>
          ) : null}
          {charger.connector_types?.map((c) => (
            <View key={c} style={styles.chipOutline}>
              <Text style={styles.chipOutlineText}>{labelFor(CONNECTOR_TYPES, c)}</Text>
            </View>
          ))}
        </View>

        <View style={styles.bottomRow}>
          <View style={styles.ownerInfo}>
            {charger.owner ? (
              <>
                <Text style={styles.ownerName} numberOfLines={1}>{charger.owner.name}</Text>
                <Ionicons name="star" size={12} color={COLORS.amber} />
                <Text style={styles.rating}>
                  {charger.owner.total_reviews > 0 ? charger.owner.trust_score.toFixed(1) : 'New'}
                </Text>
              </>
            ) : (
              <Text style={styles.rating}>{charger.available_hours}</Text>
            )}
          </View>

          {footer ? (
            footer
          ) : !isOwner ? (
            <View style={styles.actionRow}>
              {onShowRoute ? (
                <Button small variant="secondary" title="Route" icon="navigate-outline" onPress={() => onShowRoute(charger)} />
              ) : null}
              {onRequest ? (
                <Button
                  small
                  title={charger.status === 'available' ? 'Request' : 'In Use'}
                  disabled={charger.status !== 'available'}
                  onPress={() => onRequest(charger)}
                />
              ) : null}
            </View>
          ) : null}
        </View>
      </Card>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  selected: { borderColor: COLORS.primary, borderWidth: 2 },
  topRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start' },
  badgeRow: { flexDirection: 'row', alignItems: 'center', flexWrap: 'wrap', gap: 6, marginBottom: 6 },
  ownerPill: {
    backgroundColor: COLORS.skySoft,
    borderWidth: 1,
    borderColor: COLORS.skyBorder,
    borderRadius: 99,
    paddingHorizontal: 7,
    paddingVertical: 2,
  },
  ownerText: { fontSize: 10, fontWeight: '700', color: COLORS.skyText },
  typeLabel: { fontSize: 11, color: COLORS.slate500, fontWeight: '500' },
  title: { fontSize: 15, fontWeight: '800', color: COLORS.slate900 },
  locRow: { flexDirection: 'row', alignItems: 'center', gap: 3, marginTop: 3 },
  locText: { fontSize: 12, color: COLORS.slate500, flex: 1 },
  price: { fontSize: 13.5, fontWeight: '800', color: COLORS.primaryDark },
  dist: { fontSize: 11, color: COLORS.slate500, marginTop: 2 },
  chips: { flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 11 },
  chipStrong: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 3,
    backgroundColor: COLORS.slate100,
    borderRadius: 8,
    paddingHorizontal: 8,
    paddingVertical: 4,
  },
  chipStrongText: { fontSize: 11, fontWeight: '700', color: COLORS.slate800 },
  chip: { backgroundColor: COLORS.slate100, borderRadius: 8, paddingHorizontal: 8, paddingVertical: 4 },
  chipText: { fontSize: 11, fontWeight: '600', color: COLORS.slate700 },
  chipOutline: {
    borderWidth: 1,
    borderColor: COLORS.slate200,
    borderRadius: 8,
    paddingHorizontal: 8,
    paddingVertical: 3,
  },
  chipOutlineText: { fontSize: 11, fontWeight: '600', color: COLORS.slate600 },
  bottomRow: {
    marginTop: 12,
    paddingTop: 10,
    borderTopWidth: 1,
    borderTopColor: COLORS.slate100,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 8,
  },
  ownerInfo: { flexDirection: 'row', alignItems: 'center', gap: 4, flex: 1 },
  ownerName: { fontSize: 12, fontWeight: '700', color: COLORS.slate800, maxWidth: 120 },
  rating: { fontSize: 12, fontWeight: '700', color: COLORS.slate600 },
  actionRow: { flexDirection: 'row', gap: 6 },
});
