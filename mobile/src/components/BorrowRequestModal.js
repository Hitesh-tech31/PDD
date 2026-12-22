import React, { useEffect, useState } from 'react';
import { StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { requestService } from '../services/requestService';
import { useToast } from '../context/ToastContext';
import { COLORS } from '../theme/colors';
import { CONNECTOR_TYPES, DURATION_OPTIONS, labelFor } from '../utils/constants';
import { extractErrorMessage, formatSharingLabel } from '../utils/formatters';
import { Button, ErrorBanner, Input, ModalShell } from './UI';

export function BorrowRequestModal({ visible, charger, onClose, onSubmitted }) {
  const toast = useToast();
  const [connector, setConnector] = useState('usb_c');
  const [duration, setDuration] = useState(60);
  const [message, setMessage] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (visible && charger) {
      setConnector(charger.connector_types?.[0] || 'usb_c');
      setDuration(60);
      setMessage('');
      setError('');
    }
  }, [visible, charger]);

  if (!charger) return null;

  const submit = async () => {
    setError('');
    setSubmitting(true);
    try {
      await requestService.create({
        charger_id: charger.id,
        requested_duration_minutes: duration,
        needed_connector: connector,
        message: message.trim() || undefined,
      });
      toast.success('Borrow request sent! Check the Requests tab.');
      onSubmitted?.();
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
      title="Request to Borrow"
      subtitle={`${charger.title} · ${formatSharingLabel(charger.sharing_type, charger.price_amount)}`}
    >
      <ErrorBanner message={error} />
      <View style={styles.notice}>
        <Ionicons name="shield-checkmark" size={18} color={COLORS.primaryDark} />
        <Text style={styles.noticeText}>
          After the lender approves, you get a 4-digit Pickup PIN and exact meeting instructions.
        </Text>
      </View>

      <Text style={styles.label}>Connector Needed</Text>
      <View style={styles.chipWrap}>
        {charger.connector_types?.map((c) => {
          const active = connector === c;
          return (
            <TouchableOpacity
              key={c}
              onPress={() => setConnector(c)}
              style={[styles.pill, active && styles.pillActive]}
            >
              <Text style={[styles.pillText, active && styles.pillTextActive]}>
                {labelFor(CONNECTOR_TYPES, c)}
              </Text>
            </TouchableOpacity>
          );
        })}
      </View>

      <Text style={styles.label}>Desired Duration</Text>
      <View style={styles.chipWrap}>
        {DURATION_OPTIONS.map((d) => {
          const active = duration === d.value;
          return (
            <TouchableOpacity
              key={d.value}
              onPress={() => setDuration(d.value)}
              style={[styles.pill, active && styles.pillActive]}
            >
              <Text style={[styles.pillText, active && styles.pillTextActive]}>{d.label}</Text>
            </TouchableOpacity>
          );
        })}
      </View>

      <Input
        label="Message (Optional)"
        placeholder="e.g., At 7% battery, walking over in 5 min!"
        value={message}
        onChangeText={setMessage}
        multiline
        maxLength={300}
      />

      <Button title="Send Borrow Request" onPress={submit} loading={submitting} icon="paper-plane-outline" />
    </ModalShell>
  );
}

const styles = StyleSheet.create({
  notice: {
    flexDirection: 'row',
    gap: 8,
    backgroundColor: COLORS.primarySoft,
    borderWidth: 1,
    borderColor: COLORS.primaryBorder,
    borderRadius: 12,
    padding: 11,
    marginBottom: 14,
  },
  noticeText: { flex: 1, fontSize: 12, color: '#064E3B', lineHeight: 17 },
  label: { fontSize: 12, fontWeight: '700', color: COLORS.slate700, marginBottom: 7 },
  chipWrap: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 14 },
  pill: {
    borderWidth: 1,
    borderColor: COLORS.slate200,
    backgroundColor: COLORS.white,
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 8,
  },
  pillActive: { backgroundColor: COLORS.primarySoft, borderColor: COLORS.primary },
  pillText: { fontSize: 12.5, fontWeight: '600', color: COLORS.slate600 },
  pillTextActive: { color: COLORS.primaryDark, fontWeight: '700' },
});
