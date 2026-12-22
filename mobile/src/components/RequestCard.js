import React from 'react';
import { Linking, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useElapsedTimer } from '../hooks/useElapsedTimer';
import { COLORS } from '../theme/colors';
import { CONNECTOR_TYPES, labelFor } from '../utils/constants';
import { formatDateTime } from '../utils/formatters';
import { Button, Card, StatusBadge } from './UI';

export function RequestCard({
  request,
  onApprove,
  onDecline,
  onCancel,
  onOpenVerify,
  onOpenReview,
}) {
  const isLender = request.viewer_role === 'lender';
  const party = isLender ? request.borrower : request.lender;
  const elapsed = useElapsedTimer(request.started_at, request.status === 'active');

  return (
    <Card style={{ gap: 10 }}>
      <View style={styles.topRow}>
        <View style={{ flex: 1, paddingRight: 8 }}>
          <View style={styles.metaRow}>
            <StatusBadge status={request.status} />
            <Text style={styles.roleText}>{isLender ? 'Incoming' : 'Outgoing'}</Text>
          </View>
          <Text style={styles.title}>{request.charger?.title || 'Charger'}</Text>
          <Text style={styles.sub}>
            {labelFor(CONNECTOR_TYPES, request.needed_connector)} · {request.requested_duration_minutes} min ·{' '}
            {formatDateTime(request.created_at)}
          </Text>
        </View>
        {request.status === 'active' ? (
          <View style={styles.timerBox}>
            <Text style={styles.timerLabel}>ELAPSED</Text>
            <Text style={styles.timerValue}>{elapsed}</Text>
          </View>
        ) : null}
      </View>

      {party ? (
        <View style={styles.partyBox}>
          <View style={{ flex: 1 }}>
            <Text style={styles.partyText}>
              <Text style={{ color: COLORS.slate500 }}>{isLender ? 'Borrower: ' : 'Lender: '}</Text>
              <Text style={{ fontWeight: '700', color: COLORS.slate900 }}>{party.name}</Text>
              {'  '}
              <Ionicons name="star" size={11} color={COLORS.amber} />{' '}
              <Text style={{ color: COLORS.amberText, fontWeight: '700' }}>
                {party.total_reviews > 0 ? party.trust_score.toFixed(1) : 'New'}
              </Text>
            </Text>
          </View>
          {party.phone ? (
            <TouchableOpacity
              onPress={() => Linking.openURL(`tel:${party.phone}`)}
              style={styles.phoneBtn}
            >
              <Ionicons name="call-outline" size={14} color={COLORS.primaryDark} />
              <Text style={styles.phoneText}>Call</Text>
            </TouchableOpacity>
          ) : null}
        </View>
      ) : null}

      {request.message ? <Text style={styles.message}>“{request.message}”</Text> : null}

      {request.charger?.meeting_instructions ? (
        <View style={styles.meetingBox}>
          <Text style={styles.meetingTitle}>
            <Ionicons name="location" size={13} color={COLORS.sky} /> Exact Meeting Instructions (Unlocked)
          </Text>
          <Text style={styles.meetingText}>{request.charger.meeting_instructions}</Text>
        </View>
      ) : null}

      {!isLender && request.pickup_pin ? (
        <View style={styles.pickupPinBox}>
          <View style={{ flex: 1 }}>
            <Text style={styles.pickupTitle}>Your Pickup PIN</Text>
            <Text style={styles.pickupSub}>Share with lender on pickup</Text>
          </View>
          <Text style={styles.pinCode}>{request.pickup_pin}</Text>
        </View>
      ) : null}

      {!isLender && request.return_pin ? (
        <View style={styles.returnPinBox}>
          <View style={{ flex: 1 }}>
            <Text style={styles.returnTitle}>Your Return PIN</Text>
            <Text style={styles.returnSub}>Share with lender on return</Text>
          </View>
          <Text style={[styles.pinCode, { color: COLORS.amberText, borderColor: COLORS.amberBorder }]}>
            {request.return_pin}
          </Text>
        </View>
      ) : null}

      <View style={styles.actions}>
        {isLender && request.status === 'pending' ? (
          <>
            <Button small variant="secondary" title="Decline" onPress={() => onDecline?.(request)} />
            <Button small title="Approve" icon="checkmark" onPress={() => onApprove?.(request)} />
          </>
        ) : null}
        {isLender && request.status === 'approved' ? (
          <>
            <Button small variant="secondary" title="Cancel" onPress={() => onDecline?.(request)} />
            <Button small title="Verify Pickup PIN" icon="key-outline" onPress={() => onOpenVerify?.(request, 'pickup')} />
          </>
        ) : null}
        {isLender && request.status === 'active' ? (
          <Button small title="Verify Return PIN" icon="key-outline" onPress={() => onOpenVerify?.(request, 'return')} />
        ) : null}
        {!isLender && (request.status === 'pending' || request.status === 'approved') ? (
          <Button small variant="secondary" title="Cancel Request" onPress={() => onCancel?.(request)} />
        ) : null}
        {request.status === 'completed' && !request.reviewed_by_me ? (
          <Button small title="Rate Exchange" icon="star-outline" onPress={() => onOpenReview?.(request)} />
        ) : null}
        {request.status === 'completed' && request.reviewed_by_me ? (
          <View style={styles.reviewedPill}>
            <Ionicons name="star" size={13} color={COLORS.primaryDark} />
            <Text style={styles.reviewedText}>Reviewed</Text>
          </View>
        ) : null}
      </View>
    </Card>
  );
}

const styles = StyleSheet.create({
  topRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start' },
  metaRow: { flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 5 },
  roleText: { fontSize: 11, fontWeight: '600', color: COLORS.slate500 },
  title: { fontSize: 15, fontWeight: '800', color: COLORS.slate900 },
  sub: { fontSize: 11.5, color: COLORS.slate500, marginTop: 2 },
  timerBox: {
    backgroundColor: COLORS.primarySoft,
    borderWidth: 1,
    borderColor: COLORS.primaryBorder,
    borderRadius: 10,
    paddingHorizontal: 10,
    paddingVertical: 6,
    alignItems: 'flex-end',
  },
  timerLabel: { fontSize: 9, fontWeight: '800', color: COLORS.primaryDark },
  timerValue: { fontSize: 15, fontWeight: '800', color: '#064E3B', fontVariant: ['tabular-nums'] },
  partyBox: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: COLORS.bg,
    borderRadius: 10,
    paddingHorizontal: 11,
    paddingVertical: 8,
  },
  partyText: { fontSize: 12.5 },
  phoneBtn: { flexDirection: 'row', alignItems: 'center', gap: 4 },
  phoneText: { fontSize: 12, fontWeight: '700', color: COLORS.primaryDark },
  message: {
    fontSize: 12.5,
    fontStyle: 'italic',
    color: COLORS.slate600,
    borderLeftWidth: 3,
    borderLeftColor: COLORS.primary,
    paddingLeft: 10,
  },
  meetingBox: {
    backgroundColor: COLORS.skySoft,
    borderWidth: 1,
    borderColor: COLORS.skyBorder,
    borderRadius: 11,
    padding: 10,
  },
  meetingTitle: { fontSize: 11.5, fontWeight: '800', color: COLORS.skyText, marginBottom: 3 },
  meetingText: { fontSize: 12.5, color: '#0C4A6E', lineHeight: 17 },
  pickupPinBox: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: COLORS.primarySoft,
    borderWidth: 1,
    borderColor: COLORS.primaryBorder,
    borderRadius: 12,
    padding: 11,
  },
  pickupTitle: { fontSize: 12.5, fontWeight: '800', color: '#064E3B' },
  pickupSub: { fontSize: 11, color: COLORS.primaryDark },
  returnPinBox: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: COLORS.amberSoft,
    borderWidth: 1,
    borderColor: COLORS.amberBorder,
    borderRadius: 12,
    padding: 11,
  },
  returnTitle: { fontSize: 12.5, fontWeight: '800', color: COLORS.amberText },
  returnSub: { fontSize: 11, color: '#B45309' },
  pinCode: {
    backgroundColor: COLORS.white,
    borderWidth: 1,
    borderColor: COLORS.primaryBorder,
    borderRadius: 10,
    paddingHorizontal: 13,
    paddingVertical: 5,
    fontSize: 20,
    fontWeight: '800',
    letterSpacing: 4,
    color: '#064E3B',
  },
  actions: {
    flexDirection: 'row',
    justifyContent: 'flex-end',
    flexWrap: 'wrap',
    gap: 8,
    paddingTop: 6,
    borderTopWidth: 1,
    borderTopColor: COLORS.slate100,
  },
  reviewedPill: { flexDirection: 'row', alignItems: 'center', gap: 4, paddingVertical: 4 },
  reviewedText: { fontSize: 12, fontWeight: '700', color: COLORS.primaryDark },
});
