import React, { useCallback, useState } from 'react';
import { RefreshControl, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect } from '@react-navigation/native';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { useElapsedTimer } from '../hooks/useElapsedTimer';
import { analyticsService } from '../services/analyticsService';
import { chargerService } from '../services/chargerService';
import { Button, Card, ErrorBanner, LoadingView, StatusBadge } from '../components/UI';
import { COLORS } from '../theme/colors';
import { CONNECTOR_TYPES, labelFor } from '../utils/constants';
import { extractErrorMessage, formatDateTime } from '../utils/formatters';

function ActiveSessionBanner({ session, onOpenRequests, onExplore }) {
  const elapsed = useElapsedTimer(session?.started_at, session?.status === 'active');

  if (!session) {
    return (
      <Card style={styles.ctaCard}>
        <Text style={styles.ctaEyebrow}>⚡ NEED A BOOST?</Text>
        <Text style={styles.ctaTitle}>Find nearby chargers in seconds</Text>
        <Text style={styles.ctaSub}>Discover verified power banks, adapters, and partner cafes.</Text>
        <Button title="Explore Nearby Map" icon="map-outline" onPress={onExplore} style={{ marginTop: 12 }} />
      </Card>
    );
  }

  const isBorrower = session.viewer_role === 'borrower';
  const pin = session.status === 'approved' ? session.pickup_pin : session.return_pin;

  return (
    <Card style={styles.activeCard}>
      <View style={styles.activeTop}>
        <StatusBadge status={session.status} />
        {session.status === 'active' ? (
          <Text style={styles.activeTimer}>{elapsed}</Text>
        ) : null}
      </View>
      <Text style={styles.activeTitle}>{session.charger?.title}</Text>
      <Text style={styles.activeLoc}>
        {session.charger?.meeting_instructions || session.charger?.area_label}
      </Text>
      {isBorrower && pin ? (
        <View style={styles.pinBar}>
          <Text style={styles.pinLabel}>
            {session.status === 'approved' ? 'Pickup PIN' : 'Return PIN'}
          </Text>
          <Text style={styles.pinValue}>{pin}</Text>
        </View>
      ) : null}
      <TouchableOpacity onPress={onOpenRequests} style={styles.manageLink}>
        <Text style={styles.manageText}>Manage Session →</Text>
      </TouchableOpacity>
    </Card>
  );
}

export function DashboardScreen({ navigation }) {
  const { user } = useAuth();
  const toast = useToast();
  const [summary, setSummary] = useState(null);
  const [activeSession, setActiveSession] = useState(null);
  const [recent, setRecent] = useState([]);
  const [insights, setInsights] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');
  const [toggling, setToggling] = useState(false);

  const load = useCallback(async (isRefresh = false) => {
    if (isRefresh) setRefreshing(true);
    else setLoading(true);
    setError('');
    try {
      const [sum, act, rec, ins] = await Promise.all([
        analyticsService.getDashboardSummary(),
        analyticsService.getActiveSession(),
        analyticsService.getRecentActivity(5),
        analyticsService.getInsights(),
      ]);
      setSummary(sum);
      setActiveSession(act);
      setRecent(rec);
      setInsights(ins);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      load(false);
    }, [load])
  );

  const togglePrimary = async () => {
    if (!summary?.primary_charger_id) return;
    const next = summary.primary_charger_status === 'available' ? 'offline' : 'available';
    setToggling(true);
    try {
      await chargerService.updateStatus(summary.primary_charger_id, next);
      toast.success(`Primary charger marked ${next}.`);
      load(true);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setToggling(false);
    }
  };

  if (loading && !summary) {
    return (
      <SafeAreaView style={styles.safe}>
        <LoadingView label="Loading dashboard..." />
      </SafeAreaView>
    );
  }

  const maxWeekly = Math.max(1, ...(summary?.weekly_activity || []).map((d) => d.total || 0));

  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      <ScrollView
        contentContainerStyle={styles.scroll}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => load(true)} tintColor={COLORS.primary} />}
      >
        <View style={styles.header}>
          <View style={{ flex: 1 }}>
            <Text style={styles.role}>{summary?.active_role || 'Member'}</Text>
            <Text style={styles.greeting}>Hi, {user?.name?.split(' ')[0]} 👋</Text>
          </View>
          <TouchableOpacity onPress={() => navigation.navigate('Analytics')} style={styles.analyticsBtn}>
            <Ionicons name="bar-chart-outline" size={18} color={COLORS.slate800} />
          </TouchableOpacity>
        </View>

        <ErrorBanner message={error} onRetry={() => load(false)} />

        {summary?.primary_charger_id && summary.primary_charger_status !== 'in_use' ? (
          <Button
            small
            variant={summary.primary_charger_status === 'available' ? 'primary' : 'secondary'}
            icon="power"
            loading={toggling}
            title={
              summary.primary_charger_status === 'available'
                ? 'My Charger: Available (Tap to pause)'
                : 'My Charger: Offline (Tap to go live)'
            }
            onPress={togglePrimary}
            style={{ marginBottom: 14 }}
          />
        ) : null}

        <ActiveSessionBanner
          session={activeSession}
          onExplore={() => navigation.navigate('Explore')}
          onOpenRequests={() => navigation.navigate('Requests')}
        />

        <View style={styles.statsGrid}>
          <Card style={styles.statCard}>
            <Ionicons name="battery-charging" size={18} color={COLORS.primaryDark} />
            <Text style={styles.statVal}>{summary?.battery_rescues ?? 0}</Text>
            <Text style={styles.statLbl}>Battery Rescues</Text>
          </Card>
          <Card style={styles.statCard}>
            <Ionicons name="star" size={18} color={COLORS.amber} />
            <Text style={styles.statVal}>
              {summary?.total_reviews > 0 ? summary.trust_score.toFixed(1) : 'New'}
            </Text>
            <Text style={styles.statLbl}>{summary?.total_reviews ?? 0} reviews</Text>
          </Card>
          <Card style={styles.statCard}>
            <Ionicons name="swap-horizontal" size={18} color={COLORS.sky} />
            <Text style={styles.statVal}>
              {(summary?.pending_incoming ?? 0) + (summary?.pending_outgoing ?? 0)}
            </Text>
            <Text style={styles.statLbl}>Pending Requests</Text>
          </Card>
          <Card style={styles.statCard}>
            <Ionicons name="flash" size={18} color={COLORS.slate700} />
            <Text style={styles.statVal}>{summary?.total_listings ?? 0}</Text>
            <Text style={styles.statLbl}>{summary?.available_listings ?? 0} online</Text>
          </Card>
        </View>

        {/* Weekly Activity Mini Bar Chart */}
        <Card style={{ marginTop: 14 }}>
          <View style={styles.secRow}>
            <Text style={styles.secTitle}>Weekly Activity</Text>
            <TouchableOpacity onPress={() => navigation.navigate('Analytics')}>
              <Text style={styles.secLink}>Full Analytics →</Text>
            </TouchableOpacity>
          </View>
          <View style={styles.barChart}>
            {(summary?.weekly_activity || []).map((d) => (
              <View key={d.date} style={styles.barCol}>
                <Text style={styles.barCount}>{d.total > 0 ? d.total : ''}</Text>
                <View style={styles.barTrack}>
                  <View
                    style={[
                      styles.barFill,
                      { height: `${Math.max(d.total > 0 ? 12 : 3, (d.total / maxWeekly) * 100)}%` },
                    ]}
                  />
                </View>
                <Text style={styles.barDay}>{d.day}</Text>
              </View>
            ))}
          </View>
        </Card>

        {/* Top Connectors */}
        {summary?.connector_breakdown?.length > 0 ? (
          <Card style={{ marginTop: 14 }}>
            <Text style={styles.secTitle}>Connector Usage</Text>
            <View style={{ gap: 8, marginTop: 10 }}>
              {summary.connector_breakdown.map((c) => {
                const max = Math.max(1, ...summary.connector_breakdown.map((x) => x.count));
                return (
                  <View key={c.connector} style={styles.connRow}>
                    <Text style={styles.connLabel}>{labelFor(CONNECTOR_TYPES, c.connector)}</Text>
                    <View style={styles.connTrack}>
                      <View style={[styles.connFill, { width: `${(c.count / max) * 100}%` }]} />
                    </View>
                    <Text style={styles.connCnt}>{c.count}</Text>
                  </View>
                );
              })}
            </View>
          </Card>
        ) : null}

        {/* Insights */}
        <Card style={{ marginTop: 14, gap: 8 }}>
          <Text style={styles.secTitle}>Personalized Insights</Text>
          {insights.map((ins, i) => (
            <View key={i} style={styles.insightBox}>
              <Text style={styles.insightTitle}>{ins.title}</Text>
              <Text style={styles.insightMsg}>{ins.message}</Text>
            </View>
          ))}
        </Card>

        {/* Recent Activity */}
        <Card style={{ marginTop: 14 }}>
          <View style={styles.secRow}>
            <Text style={styles.secTitle}>Recent Sessions</Text>
            <TouchableOpacity onPress={() => navigation.navigate('Requests')}>
              <Text style={styles.secLink}>View All</Text>
            </TouchableOpacity>
          </View>
          {!recent.length ? (
            <Text style={styles.emptyText}>No sessions yet — find nearby power on the Explore tab!</Text>
          ) : (
            recent.map((r) => (
              <View key={r.id} style={styles.recentRow}>
                <View style={{ flex: 1, paddingRight: 8 }}>
                  <Text style={styles.recentTitle} numberOfLines={1}>{r.charger?.title}</Text>
                  <Text style={styles.recentSub}>{r.viewer_role} · {formatDateTime(r.updated_at)}</Text>
                </View>
                <StatusBadge status={r.status} />
              </View>
            ))
          )}
        </Card>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  scroll: { padding: 16, paddingBottom: 28 },
  header: { flexDirection: 'row', alignItems: 'center', marginBottom: 14 },
  role: { fontSize: 11, fontWeight: '800', color: COLORS.primaryDark, textTransform: 'uppercase', letterSpacing: 0.7 },
  greeting: { fontSize: 25, fontWeight: '800', color: COLORS.slate900 },
  analyticsBtn: {
    width: 40,
    height: 40,
    borderRadius: 12,
    backgroundColor: COLORS.white,
    borderWidth: 1,
    borderColor: COLORS.slate200,
    alignItems: 'center',
    justifyContent: 'center',
  },
  ctaCard: { backgroundColor: COLORS.primarySoft, borderColor: COLORS.primaryBorder },
  ctaEyebrow: { fontSize: 11, fontWeight: '800', color: COLORS.primaryDark },
  ctaTitle: { fontSize: 18, fontWeight: '800', color: COLORS.slate900, marginTop: 3 },
  ctaSub: { fontSize: 13, color: COLORS.slate600, marginTop: 2 },
  activeCard: { backgroundColor: COLORS.slate900, borderColor: COLORS.slate800, gap: 8 },
  activeTop: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  activeTimer: { fontSize: 20, fontWeight: '800', color: '#34D399', fontVariant: ['tabular-nums'] },
  activeTitle: { fontSize: 19, fontWeight: '800', color: COLORS.white },
  activeLoc: { fontSize: 12.5, color: '#CBD5E1' },
  pinBar: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: 'rgba(255,255,255,0.1)',
    borderRadius: 12,
    paddingHorizontal: 14,
    paddingVertical: 10,
    marginTop: 4,
  },
  pinLabel: { fontSize: 12, fontWeight: '700', color: '#6EE7B7', textTransform: 'uppercase' },
  pinValue: { fontSize: 22, fontWeight: '800', color: COLORS.white, letterSpacing: 6 },
  manageLink: { alignSelf: 'flex-end', marginTop: 4 },
  manageText: { fontSize: 13, fontWeight: '700', color: '#34D399' },
  statsGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: 10, marginTop: 14 },
  statCard: { width: '48.4%', gap: 4 },
  statVal: { fontSize: 24, fontWeight: '800', color: COLORS.slate900 },
  statLbl: { fontSize: 11.5, fontWeight: '600', color: COLORS.slate500 },
  secRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 },
  secTitle: { fontSize: 15, fontWeight: '800', color: COLORS.slate900 },
  secLink: { fontSize: 12, fontWeight: '700', color: COLORS.primaryDark },
  barChart: { flexDirection: 'row', alignItems: 'flex-end', justifyContent: 'space-between', height: 118, gap: 6 },
  barCol: { flex: 1, alignItems: 'center', height: '100%', justifyContent: 'flex-end' },
  barCount: { fontSize: 10, fontWeight: '700', color: COLORS.slate500, marginBottom: 3 },
  barTrack: { width: '70%', height: 78, backgroundColor: COLORS.slate100, borderRadius: 6, justifyContent: 'flex-end', overflow: 'hidden' },
  barFill: { width: '100%', backgroundColor: COLORS.primary, borderRadius: 6 },
  barDay: { fontSize: 10.5, fontWeight: '600', color: COLORS.slate600, marginTop: 5 },
  connRow: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  connLabel: { width: 82, fontSize: 11.5, fontWeight: '600', color: COLORS.slate700 },
  connTrack: { flex: 1, height: 8, backgroundColor: COLORS.slate100, borderRadius: 99, overflow: 'hidden' },
  connFill: { height: '100%', backgroundColor: COLORS.sky, borderRadius: 99 },
  connCnt: { width: 24, fontSize: 11.5, fontWeight: '700', color: COLORS.slate700, textAlign: 'right' },
  insightBox: { backgroundColor: COLORS.bg, borderRadius: 11, padding: 11 },
  insightTitle: { fontSize: 12, fontWeight: '800', color: COLORS.primaryDark },
  insightMsg: { fontSize: 12.5, color: COLORS.slate600, marginTop: 2, lineHeight: 17 },
  recentRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: 10,
    borderTopWidth: 1,
    borderTopColor: COLORS.slate100,
  },
  recentTitle: { fontSize: 13.5, fontWeight: '700', color: COLORS.slate900 },
  recentSub: { fontSize: 11.5, color: COLORS.slate500, textTransform: 'capitalize', marginTop: 1 },
  emptyText: { fontSize: 13, color: COLORS.slate500, paddingVertical: 10 },
});
