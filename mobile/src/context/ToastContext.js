import React, { createContext, useCallback, useContext, useRef, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { COLORS } from '../theme/colors';

const ToastContext = createContext(null);

export function ToastProvider({ children }) {
  const insets = useSafeAreaInsets();
  const [toastState, setToastState] = useState(null);
  const timerRef = useRef(null);

  const show = useCallback((message, type = 'info', duration = 3500) => {
    if (timerRef.current) clearTimeout(timerRef.current);
    setToastState({ message, type });
    timerRef.current = setTimeout(() => setToastState(null), duration);
  }, []);

  const api = {
    success: (m) => show(m, 'success'),
    error: (m) => show(m, 'error', 4500),
    info: (m) => show(m, 'info'),
  };

  const palette =
    toastState?.type === 'success'
      ? { bg: COLORS.primarySoft, border: COLORS.primaryBorder, icon: 'checkmark-circle', color: COLORS.primaryDark }
      : toastState?.type === 'error'
      ? { bg: COLORS.roseSoft, border: COLORS.roseBorder, icon: 'alert-circle', color: COLORS.rose }
      : { bg: COLORS.slate900, border: COLORS.slate800, icon: 'information-circle', color: COLORS.white };

  return (
    <ToastContext.Provider value={api}>
      {children}
      {toastState ? (
        <View
          pointerEvents="none"
          style={[
            styles.wrap,
            { bottom: Math.max(insets.bottom + 66, 78) },
          ]}
        >
          <View style={[styles.banner, { backgroundColor: palette.bg, borderColor: palette.border }]}>
            <Ionicons name={palette.icon} size={18} color={palette.color} />
            <Text
              style={[
                styles.text,
                { color: toastState.type === 'info' ? COLORS.white : COLORS.slate900 },
              ]}
            >
              {toastState.message}
            </Text>
          </View>
        </View>
      ) : null}
    </ToastContext.Provider>
  );
}

export function useToast() {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error('useToast must be used inside ToastProvider');
  return ctx;
}

const styles = StyleSheet.create({
  wrap: { position: 'absolute', left: 16, right: 16, zIndex: 999 },
  banner: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    borderWidth: 1,
    borderRadius: 14,
    paddingHorizontal: 14,
    paddingVertical: 12,
    shadowColor: '#0F172A',
    shadowOpacity: 0.16,
    shadowRadius: 10,
    shadowOffset: { width: 0, height: 4 },
    elevation: 6,
  },
  text: { flex: 1, fontSize: 13, fontWeight: '600', lineHeight: 18 },
});
