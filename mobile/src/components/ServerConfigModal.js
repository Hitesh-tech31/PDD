import React, { useEffect, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { getApiBaseUrl, setApiBaseUrl } from '../services/api';
import { useToast } from '../context/ToastContext';
import { COLORS } from '../theme/colors';
import { Button, Input, ModalShell } from './UI';

export function ServerConfigModal({ visible, onClose }) {
  const toast = useToast();
  const [url, setUrl] = useState(getApiBaseUrl());
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (visible) setUrl(getApiBaseUrl());
  }, [visible]);

  const handleSave = async () => {
    setSaving(true);
    try {
      const saved = await setApiBaseUrl(url);
      toast.success(`Backend URL set to ${saved}`);
      onClose?.();
    } catch (err) {
      toast.error(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <ModalShell
      visible={visible}
      onClose={onClose}
      title="Backend Server URL"
      subtitle="Point Expo Go to your computer's FastAPI server."
    >
      <Input
        label="FastAPI Base URL"
        value={url}
        onChangeText={setUrl}
        autoCapitalize="none"
        autoCorrect={false}
        placeholder="http://192.168.1.11:8000/api"
      />
      <View style={styles.presets}>
        <Text style={styles.presetTitle}>Quick Presets</Text>
        <View style={styles.presetRow}>
          <Button small variant="secondary" title="LAN IP" onPress={() => setUrl('http://192.168.1.11:8000/api')} style={{ flex: 1 }} />
          <Button small variant="secondary" title="Android Emu" onPress={() => setUrl('http://10.0.2.2:8000/api')} style={{ flex: 1 }} />
          <Button small variant="secondary" title="iOS Sim" onPress={() => setUrl('http://localhost:8000/api')} style={{ flex: 1 }} />
        </View>
      </View>
      <Button title="Save Server URL" onPress={handleSave} loading={saving} icon="checkmark" />
    </ModalShell>
  );
}

const styles = StyleSheet.create({
  presets: { marginBottom: 16 },
  presetTitle: { fontSize: 11, fontWeight: '700', color: COLORS.slate500, marginBottom: 8 },
  presetRow: { flexDirection: 'row', gap: 8 },
});
