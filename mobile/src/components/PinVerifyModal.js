import React, { useEffect, useState } from 'react';
import { StyleSheet, Text, TextInput, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS } from '../theme/colors';
import { extractErrorMessage } from '../utils/formatters';
import { Button, ErrorBanner, ModalShell } from './UI';

export function PinVerifyModal({ visible, mode = 'pickup', onClose, onVerify }) {
  const [pin, setPin] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (visible) {
      setPin('');
      setError('');
    }
  }, [visible]);

  const submit = async () => {
    if (!/^\d{4}$/.test(pin.trim())) {
      setError('Enter the exact 4-digit PIN.');
      return;
    }
    setError('');
    setLoading(true);
    try {
      await onVerify(pin.trim());
      onClose?.();
    } catch (err) {
      setError(extractErrorMessage(err, 'Incorrect PIN. Please double-check with the borrower.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <ModalShell
      visible={visible}
      onClose={onClose}
      title={mode === 'pickup' ? 'Confirm Pickup Handover' : 'Confirm Charger Return'}
      subtitle={
        mode === 'pickup'
          ? 'Enter the borrower’s 4-digit Pickup PIN to start the session.'
          : 'Enter the borrower’s 4-digit Return PIN to close the session.'
      }
    >
      <ErrorBanner message={error} />
      <View style={styles.pinWrap}>
        <View style={styles.iconBox}>
          <Ionicons name="key-outline" size={24} color={COLORS.primaryDark} />
        </View>
        <TextInput
          style={styles.pinInput}
          keyboardType="number-pad"
          maxLength={4}
          placeholder="0000"
          placeholderTextColor={COLORS.slate400}
          value={pin}
          onChangeText={(t) => setPin(t.replace(/\D/g, '').slice(0, 4))}
          autoFocus
        />
        <Text style={styles.hint}>Max 5 incorrect attempts allowed per PIN.</Text>
      </View>
      <Button
        title={mode === 'pickup' ? 'Start Active Session' : 'Complete Return'}
        onPress={submit}
        loading={loading}
        disabled={pin.length !== 4}
      />
    </ModalShell>
  );
}

const styles = StyleSheet.create({
  pinWrap: { alignItems: 'center', marginVertical: 14 },
  iconBox: {
    width: 48,
    height: 48,
    borderRadius: 16,
    backgroundColor: COLORS.primarySoft,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 14,
  },
  pinInput: {
    width: 190,
    borderWidth: 2,
    borderColor: COLORS.primary,
    borderRadius: 14,
    paddingVertical: 12,
    textAlign: 'center',
    fontSize: 28,
    fontWeight: '800',
    letterSpacing: 12,
    color: COLORS.slate900,
    backgroundColor: COLORS.bg,
  },
  hint: { fontSize: 11, color: COLORS.slate500, marginTop: 10 },
});
