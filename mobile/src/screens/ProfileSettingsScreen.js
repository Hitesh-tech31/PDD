import React, { useCallback, useState } from 'react';
import { Alert, ScrollView, Share, StyleSheet, Switch, Text, TouchableOpacity, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect } from '@react-navigation/native';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { getApiBaseUrl } from '../services/api';
import { reviewService } from '../services/reviewService';
import { userService } from '../services/userService';
import { Button, Card, Input } from '../components/UI';
import { ServerConfigModal } from '../components/ServerConfigModal';
import { COLORS } from '../theme/colors';
import { VENUE_TYPES, labelFor } from '../utils/constants';
import { extractErrorMessage, formatDateTime } from '../utils/formatters';

export function ProfileSettingsScreen({ navigation }) {
  const { user, updateUser, logout } = useAuth();
  const toast = useToast();

  const [name, setName] = useState(user?.name || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [bio, setBio] = useState(user?.bio || '');
  const [defaultArea, setDefaultArea] = useState(user?.default_area || '');
  const [showPhone, setShowPhone] = useState(Boolean(user?.preferences?.show_phone_after_approval));
  const [emailAlerts, setEmailAlerts] = useState(user?.preferences?.email_notifications ?? true);
  const [saving, setSaving] = useState(false);

  const [reviewData, setReviewData] = useState(null);
  const [serverOpen, setServerOpen] = useState(false);

  useFocusEffect(
    useCallback(() => {
      if (!user?.id) return;
      reviewService.getForUser(user.id).then(setReviewData).catch(() => {});
    }, [user?.id])
  );

  const saveProfile = async () => {
    setSaving(true);
    try {
      const updated = await userService.updateProfile({
        name: name.trim(),
        phone: phone.trim() || null,
        bio: bio.trim() || null,
        default_area: defaultArea.trim() || null,
        preferences: {
          ...(user?.preferences || {}),
          email_notifications: emailAlerts,
          show_phone_after_approval: showPhone,
        },
      });
      await updateUser(updated);
      toast.success('Profile & preferences saved.');
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleExport = async () => {
    try {
      const data = await userService.exportData();
      await Share.share({
        title: 'RechargeMe Data Export',
        message: JSON.stringify(data, null, 2),
      });
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleDelete = () => {
    Alert.alert(
      'Delete Account?',
      'This permanently deletes your profile, listed chargers, and tokens.',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete Account',
          style: 'destructive',
          onPress: async () => {
            try {
              await userService.deleteAccount();
              toast.success('Account deleted.');
              await logout();
            } catch (err) {
              toast.error(extractErrorMessage(err));
            }
          },
        },
      ]
    );
  };

  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      <ScrollView contentContainerStyle={styles.scroll}>
        <Text style={styles.title}>Profile &amp; Settings</Text>

        {/* Trust Banner */}
        <Card style={styles.trustCard}>
          <View style={styles.trustRow}>
            <View style={styles.avatar}>
              <Text style={styles.avatarText}>{user?.name?.[0]?.toUpperCase() || 'U'}</Text>
            </View>
            <View style={{ flex: 1 }}>
              <Text style={styles.userName}>{user?.name}</Text>
              <Text style={styles.userEmail}>{user?.email}</Text>
              <Text style={styles.venueBadge}>{labelFor(VENUE_TYPES, user?.venue_type)}</Text>
            </View>
            <View style={{ alignItems: 'flex-end' }}>
              <Text style={styles.scoreVal}>
                {reviewData?.total_reviews > 0 ? reviewData.trust_score.toFixed(1) : 'New'}
              </Text>
              <Text style={styles.scoreSub}>
                <Ionicons name="star" size={11} color={COLORS.amber} /> {reviewData?.total_reviews ?? 0} reviews
              </Text>
            </View>
          </View>
        </Card>

        <Button
          variant="dark"
          icon="bar-chart-outline"
          title="Open Power-Sharing Analytics"
          onPress={() => navigation.navigate('Analytics')}
          style={{ marginTop: 12 }}
        />

        {/* Profile Form */}
        <Card style={{ marginTop: 14 }}>
          <Text style={styles.secTitle}>Profile &amp; Privacy</Text>
          <Input label="Display Name" value={name} onChangeText={setName} />
          <Input label="Phone (Private)" keyboardType="phone-pad" value={phone} onChangeText={setPhone} placeholder="Hidden unless enabled below" />
          <Input label="Default Area" value={defaultArea} onChangeText={setDefaultArea} placeholder="e.g., Thandalam, Chennai" />
          <Input label="Bio" value={bio} onChangeText={setBio} multiline placeholder="Share when you're usually available..." />

          <View style={styles.switchRow}>
            <Text style={styles.switchLbl}>Email alerts for requests</Text>
            <Switch value={emailAlerts} onValueChange={setEmailAlerts} trackColor={{ true: COLORS.primary }} />
          </View>
          <View style={styles.switchRow}>
            <Text style={styles.switchLbl}>Show phone after approval</Text>
            <Switch value={showPhone} onValueChange={setShowPhone} trackColor={{ true: COLORS.primary }} />
          </View>

          <Button title="Save Changes" icon="save-outline" loading={saving} onPress={saveProfile} style={{ marginTop: 6 }} />
        </Card>

        {/* Received Reviews */}
        {reviewData?.reviews?.length > 0 ? (
          <Card style={{ marginTop: 14 }}>
            <Text style={styles.secTitle}>Recent Reviews</Text>
            {reviewData.reviews.slice(0, 4).map((rv) => (
              <View key={rv.id} style={styles.revRow}>
                <View style={styles.revTop}>
                  <Text style={styles.revName}>{rv.reviewer?.name || 'Member'}</Text>
                  <Text style={styles.revStars}>{'★'.repeat(rv.rating)}</Text>
                </View>
                {rv.comment ? <Text style={styles.revComment}>{rv.comment}</Text> : null}
                <Text style={styles.revDate}>{formatDateTime(rv.created_at)}</Text>
              </View>
            ))}
          </Card>
        ) : null}

        {/* Server URL + Data + Logout */}
        <Card style={{ marginTop: 14, gap: 10 }}>
          <TouchableOpacity style={styles.menuRow} onPress={() => setServerOpen(true)}>
            <Ionicons name="server-outline" size={18} color={COLORS.slate700} />
            <View style={{ flex: 1 }}>
              <Text style={styles.menuTitle}>Backend API Server URL</Text>
              <Text style={styles.menuSub} numberOfLines={1}>{getApiBaseUrl()}</Text>
            </View>
            <Ionicons name="chevron-forward" size={18} color={COLORS.slate400} />
          </TouchableOpacity>

          <TouchableOpacity style={styles.menuRow} onPress={handleExport}>
            <Ionicons name="download-outline" size={18} color={COLORS.slate700} />
            <Text style={[styles.menuTitle, { flex: 1 }]}>Export Personal Data (JSON)</Text>
            <Ionicons name="chevron-forward" size={18} color={COLORS.slate400} />
          </TouchableOpacity>

          <Button variant="secondary" icon="log-out-outline" title="Sign Out" onPress={logout} />
          <Button variant="danger" icon="trash-outline" title="Delete Account" onPress={handleDelete} />
        </Card>
      </ScrollView>

      <ServerConfigModal visible={serverOpen} onClose={() => setServerOpen(false)} />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  scroll: { padding: 16, paddingBottom: 30 },
  title: { fontSize: 24, fontWeight: '800', color: COLORS.slate900, marginBottom: 12 },
  trustCard: { backgroundColor: COLORS.slate900, borderColor: COLORS.slate800 },
  trustRow: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  avatar: { width: 48, height: 48, borderRadius: 16, backgroundColor: COLORS.primary, alignItems: 'center', justifyContent: 'center' },
  avatarText: { fontSize: 20, fontWeight: '800', color: COLORS.white },
  userName: { fontSize: 16, fontWeight: '800', color: COLORS.white },
  userEmail: { fontSize: 12, color: '#94A3B8' },
  venueBadge: { fontSize: 11, fontWeight: '700', color: '#34D399', marginTop: 2 },
  scoreVal: { fontSize: 24, fontWeight: '800', color: COLORS.white },
  scoreSub: { fontSize: 11, color: '#CBD5E1' },
  secTitle: { fontSize: 15, fontWeight: '800', color: COLORS.slate900, marginBottom: 10 },
  switchRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 },
  switchLbl: { fontSize: 13.5, fontWeight: '600', color: COLORS.slate700 },
  revRow: { paddingVertical: 9, borderTopWidth: 1, borderTopColor: COLORS.slate100 },
  revTop: { flexDirection: 'row', justifyContent: 'space-between' },
  revName: { fontSize: 13, fontWeight: '700', color: COLORS.slate900 },
  revStars: { color: COLORS.amber, fontSize: 13 },
  revComment: { fontSize: 12.5, color: COLORS.slate600, marginTop: 3 },
  revDate: { fontSize: 10.5, color: COLORS.slate400, marginTop: 2 },
  menuRow: { flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 8 },
  menuTitle: { fontSize: 13.5, fontWeight: '700', color: COLORS.slate800 },
  menuSub: { fontSize: 11.5, color: COLORS.slate500 },
});
