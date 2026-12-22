import React, { useState } from 'react';
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { authService } from '../../services/authService';
import { useToast } from '../../context/ToastContext';
import { Button, ErrorBanner, Input, LogoMark } from '../../components/UI';
import { COLORS } from '../../theme/colors';
import { extractErrorMessage } from '../../utils/formatters';

export function ForgotPasswordScreen({ navigation }) {
  const toast = useToast();
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [step, setStep] = useState('request'); // 'request' | 'reset'
  const [info, setInfo] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const requestReset = async () => {
    setError('');
    setLoading(true);
    try {
      const res = await authService.forgotPassword(email.trim());
      setInfo(res.message);
      if (res.dev_reset_token) setToken(res.dev_reset_token);
      setStep('reset');
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const confirmReset = async () => {
    setError('');
    setLoading(true);
    try {
      await authService.resetPassword(token.trim(), newPassword);
      toast.success('Password updated! Please sign in.');
      navigation.navigate('Login');
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.scroll} keyboardShouldPersistTaps="handled">
        <View style={styles.brand}>
          <LogoMark />
          <Text style={styles.title}>{step === 'request' ? 'Reset Password' : 'Enter New Password'}</Text>
        </View>
        <View style={styles.card}>
          <ErrorBanner message={error} />
          {info ? <Text style={styles.info}>{info}</Text> : null}
          {step === 'request' ? (
            <>
              <Input label="Registered Email" keyboardType="email-address" autoCapitalize="none" value={email} onChangeText={setEmail} placeholder="you@example.com" />
              <Button title="Send Reset Link" icon="mail-outline" onPress={requestReset} loading={loading} />
            </>
          ) : (
            <>
              <Input label="Reset Token" value={token} onChangeText={setToken} autoCapitalize="none" />
              <Input label="New Password" secureTextEntry value={newPassword} onChangeText={setNewPassword} placeholder="8+ chars, letters & numbers" />
              <Button title="Update Password" icon="lock-closed-outline" onPress={confirmReset} loading={loading} />
            </>
          )}
          <TouchableOpacity onPress={() => navigation.goBack()} style={styles.back}>
            <Text style={styles.link}>← Back to Sign In</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  scroll: { flexGrow: 1, justifyContent: 'center', padding: 20 },
  brand: { alignItems: 'center', marginBottom: 20 },
  title: { fontSize: 21, fontWeight: '800', color: COLORS.slate900, marginTop: 12 },
  card: { backgroundColor: COLORS.white, borderRadius: 20, borderWidth: 1, borderColor: COLORS.slate200, padding: 20 },
  info: {
    backgroundColor: COLORS.primarySoft,
    borderRadius: 10,
    padding: 10,
    fontSize: 12.5,
    color: '#064E3B',
    marginBottom: 12,
  },
  back: { alignItems: 'center', marginTop: 14 },
  link: { fontSize: 13, fontWeight: '700', color: COLORS.slate600 },
});
