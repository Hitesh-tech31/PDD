import React, { useState } from 'react';
import { KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Button, ErrorBanner, Input, LogoMark } from '../../components/UI';
import { COLORS } from '../../theme/colors';
import { VENUE_TYPES } from '../../utils/constants';
import { extractErrorMessage } from '../../utils/formatters';

export function RegisterScreen({ navigation }) {
  const { register } = useAuth();
  const toast = useToast();
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [phone, setPhone] = useState('');
  const [defaultArea, setDefaultArea] = useState('');
  const [venueType, setVenueType] = useState('individual');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const submit = async () => {
    setError('');
    setLoading(true);
    try {
      await register({
        name: name.trim(),
        email: email.trim(),
        password,
        phone: phone.trim() || undefined,
        default_area: defaultArea.trim() || undefined,
        venue_type: venueType,
      });
      toast.success('Account created! Welcome to RechargeMe.');
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.safe}>
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={{ flex: 1 }}>
        <ScrollView contentContainerStyle={styles.scroll} keyboardShouldPersistTaps="handled">
          <View style={styles.brand}>
            <LogoMark />
            <Text style={styles.title}>Create Account</Text>
            <Text style={styles.subtitle}>Borrow power or share spare chargers nearby.</Text>
          </View>

          <View style={styles.card}>
            <ErrorBanner message={error} />
            <Input label="Full Name / Venue *" placeholder="Alex Rivera" value={name} onChangeText={setName} />
            <Text style={styles.label}>Account Type</Text>
            <View style={styles.chips}>
              {VENUE_TYPES.map((v) => (
                <TouchableOpacity
                  key={v.value}
                  onPress={() => setVenueType(v.value)}
                  style={[styles.chip, venueType === v.value && styles.chipActive]}
                >
                  <Text style={[styles.chipText, venueType === v.value && styles.chipTextActive]}>{v.label}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <Input label="Email *" keyboardType="email-address" autoCapitalize="none" placeholder="you@example.com" value={email} onChangeText={setEmail} />
            <Input label="Password * (8+ chars, letters & numbers)" secureTextEntry placeholder="Create password" value={password} onChangeText={setPassword} />
            <Input label="Phone (Optional — hidden until approval)" keyboardType="phone-pad" placeholder="+91-..." value={phone} onChangeText={setPhone} />
            <Input label="Campus / City Area (Optional)" placeholder="e.g., Thandalam, Chennai" value={defaultArea} onChangeText={setDefaultArea} />
            <Button title="Create Account" icon="person-add-outline" onPress={submit} loading={loading} />
          </View>

          <View style={styles.footer}>
            <Text style={styles.footerText}>Already have an account? </Text>
            <TouchableOpacity onPress={() => navigation.goBack()}>
              <Text style={styles.link}>Sign in</Text>
            </TouchableOpacity>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  scroll: { flexGrow: 1, justifyContent: 'center', padding: 20 },
  brand: { alignItems: 'center', marginBottom: 18 },
  title: { fontSize: 22, fontWeight: '800', color: COLORS.slate900, marginTop: 12 },
  subtitle: { fontSize: 13, color: COLORS.slate500, marginTop: 3 },
  card: { backgroundColor: COLORS.white, borderRadius: 20, borderWidth: 1, borderColor: COLORS.slate200, padding: 18 },
  label: { fontSize: 12, fontWeight: '700', color: COLORS.slate700, marginBottom: 6 },
  chips: { flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 12 },
  chip: { borderWidth: 1, borderColor: COLORS.slate200, borderRadius: 9, paddingHorizontal: 10, paddingVertical: 6 },
  chipActive: { backgroundColor: COLORS.primarySoft, borderColor: COLORS.primary },
  chipText: { fontSize: 11.5, fontWeight: '600', color: COLORS.slate600 },
  chipTextActive: { color: COLORS.primaryDark, fontWeight: '700' },
  footer: { flexDirection: 'row', justifyContent: 'center', marginTop: 16 },
  footerText: { fontSize: 13.5, color: COLORS.slate600 },
  link: { fontSize: 13.5, fontWeight: '700', color: COLORS.primaryDark },
});
