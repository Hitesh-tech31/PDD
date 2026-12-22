import React, { useState } from 'react';
import { KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Button, ErrorBanner, Input, LogoMark } from '../../components/UI';
import { ServerConfigModal } from '../../components/ServerConfigModal';
import { COLORS } from '../../theme/colors';
import { extractErrorMessage } from '../../utils/formatters';

export function LoginScreen({ navigation }) {
  const { login } = useAuth();
  const toast = useToast();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [serverOpen, setServerOpen] = useState(false);

  const submit = async () => {
    setError('');
    setLoading(true);
    try {
      await login(email.trim(), password);
      toast.success('Welcome back to RechargeMe!');
    } catch (err) {
      setError(extractErrorMessage(err, 'Invalid email or password.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.safe}>
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={{ flex: 1 }}>
        <ScrollView contentContainerStyle={styles.scroll} keyboardShouldPersistTaps="handled">
          <TouchableOpacity onPress={() => setServerOpen(true)} style={styles.serverPill}>
            <Ionicons name="server-outline" size={14} color={COLORS.slate600} />
            <Text style={styles.serverText}>Server URL</Text>
          </TouchableOpacity>

          <View style={styles.brand}>
            <LogoMark />
            <Text style={styles.title}>Sign in to RechargeMe</Text>
            <Text style={styles.subtitle}>Find nearby chargers &amp; verify handovers on the go.</Text>
          </View>

          <View style={styles.card}>
            <ErrorBanner message={error} />
            <Input
              label="Email Address"
              keyboardType="email-address"
              autoCapitalize="none"
              autoCorrect={false}
              placeholder="you@example.com"
              value={email}
              onChangeText={setEmail}
            />
            <Input
              label="Password"
              secureTextEntry
              placeholder="••••••••"
              value={password}
              onChangeText={setPassword}
            />
            <TouchableOpacity onPress={() => navigation.navigate('ForgotPassword')} style={styles.forgot}>
              <Text style={styles.link}>Forgot password?</Text>
            </TouchableOpacity>
            <Button title="Sign In" icon="log-in-outline" onPress={submit} loading={loading} />
          </View>

          <View style={styles.footer}>
            <Text style={styles.footerText}>New here? </Text>
            <TouchableOpacity onPress={() => navigation.navigate('Register')}>
              <Text style={styles.link}>Create free account</Text>
            </TouchableOpacity>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
      <ServerConfigModal visible={serverOpen} onClose={() => setServerOpen(false)} />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  scroll: { flexGrow: 1, justifyContent: 'center', padding: 20 },
  serverPill: {
    alignSelf: 'flex-end',
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    backgroundColor: COLORS.white,
    borderWidth: 1,
    borderColor: COLORS.slate200,
    borderRadius: 99,
    paddingHorizontal: 11,
    paddingVertical: 6,
    marginBottom: 20,
  },
  serverText: { fontSize: 11.5, fontWeight: '700', color: COLORS.slate600 },
  brand: { alignItems: 'center', marginBottom: 24 },
  title: { fontSize: 22, fontWeight: '800', color: COLORS.slate900, marginTop: 14 },
  subtitle: { fontSize: 13.5, color: COLORS.slate500, marginTop: 4, textAlign: 'center' },
  card: {
    backgroundColor: COLORS.white,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: COLORS.slate200,
    padding: 20,
  },
  forgot: { alignSelf: 'flex-end', marginBottom: 14, marginTop: -4 },
  link: { fontSize: 13, fontWeight: '700', color: COLORS.primaryDark },
  footer: { flexDirection: 'row', justifyContent: 'center', marginTop: 20 },
  footerText: { fontSize: 13.5, color: COLORS.slate600 },
});
