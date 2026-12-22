import React, { useCallback, useState } from 'react';
import { RefreshControl, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect } from '@react-navigation/native';
import { analyticsService } from '../services/analyticsService';
import { Card, ErrorBanner, LoadingView } from '../components/UI';
import { COLORS } from '../theme/colors';
import { CONNECTOR_TYPES, labelFor } from '../utils/constants';
import { extractErrorMessage } from '../utils/formatters';

export function AnalyticsScreen() {
  const [scope, setScope] = useState('personal');
  const [overview, setOverview] = useState(null);
  const [connectors, setConnectors] = useState([]);
  const [peaks, setPeaks] = useState({ by_day: [], by_hour: [] });
  const [impact, setImpact] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');

  const load = useCallback(
    async (isRefresh = false) => {
      if (isRefresh) setRefreshing(true);
      else setLoading(true);
      setError('');
      try {
        const params = { scope };
        const [ov, con, pk, imp] = await Promise.all([
          analyticsService.getOverview(params),
          analyticsService.getConnectors(params),
          analyticsService.getPeakHours(params),
          analyticsService.getImpact(params),
        ]);
        setOverview(ov);
        setConnectors(con.distribution || []);
        setPeaks(pk);
        setImpact(imp);
      } catch (err) {
        setError(extractErrorMessage(err));
      } finally {
        setLoading(false);
        setRefreshing(false);
      }
    },
    [scope]
  );

  useFocusEffect(
    useCallback(() => {
      load(false);
    }, [load])
  );

  const maxDay = Math.max(1, ...(peaks.by_day || []).map((d) => d.sessions));

  return (
    <SafeAreaView style={styles.safe} edges={['bottom']}>
      <ScrollView
        contentContainerStyle={styles.scroll}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => load(true)} tintColor={COLORS.primary} />}
      >
        <View style={styles.segment}>
          {['personal', 'community'].map((s) => (
            <TouchableOpacity key={s} onPress={() => setScope(s)} style={[styles.segBtn, scope === s && styles.segActive]}>
              <Text style={[styles.segText, scope === s && styles.segTextActive]}>
                {s === 'personal' ? 'My Activity' : 'Community'}
              </Text>
            </TouchableOpacity>
          ))}
        </View>

        <ErrorBanner message={error} onRetry={() => load(false)} />

        {loading && !overview ? (
          <LoadingView label="Aggregating live analytics..." />
        ) : (
          <>
            <View style={styles.grid}>
              <Card style={styles.kpi}>
                <Text style={styles.kpiVal}>{impact?.total_battery_rescues ?? 0}</Text>
                <Text style={styles.kpiLbl}>Battery Rescues</Text>
              </Card>
              <Card style={styles.kpi}>
                <Text style={styles.kpiVal}>{overview?.estimated_kwh_shared ?? 0}</Text>
                <Text style={styles.kpiLbl}>Est. kWh Shared</Text>
              </Card>
              <Card style={styles.kpi}>
                <Text style={styles.kpiVal}>{overview?.avg_session_duration_minutes ?? 0}m</Text>
                <Text style={styles.kpiLbl}>Avg Duration</Text>
              </Card>
              <Card style={styles.kpi}>
                <Text style={styles.kpiVal}>{impact?.estimated_co2_kg_saved ?? 0} kg</Text>
                <Text style={styles.kpiLbl}>Est. CO₂ Saved</Text>
              </Card>
            </View>

            <Card style={{ marginTop: 14 }}>
              <Text style={styles.secTitle}>Activity by Day of Week</Text>
              <View style={styles.barChart}>
                {(peaks.by_day || []).map((d) => (
                  <View key={d.day} style={styles.barCol}>
                    <Text style={styles.barCnt}>{d.sessions || ''}</Text>
                    <View style={styles.barTrack}>
                      <View style={[styles.barFill, { height: `${Math.max(d.sessions > 0 ? 12 : 3, (d.sessions / maxDay) * 100)}%` }]} />
                    </View>
                    <Text style={styles.barLbl}>{d.day}</Text>
                  </View>
                ))}
              </View>
            </Card>

            <Card style={{ marginTop: 14 }}>
              <Text style={styles.secTitle}>Connector Demand</Text>
              {!connectors.length ? (
                <Text style={styles.empty}>No connector records yet.</Text>
              ) : (
                connectors.map((c) => (
                  <View key={c.connector} style={styles.connRow}>
                    <Text style={styles.connName}>{labelFor(CONNECTOR_TYPES, c.connector)}</Text>
                    <View style={styles.connTrack}>
                      <View style={[styles.connFill, { width: `${c.percentage}%` }]} />
                    </View>
                    <Text style={styles.connPct}>{c.percentage}%</Text>
                  </View>
                ))
              )}
            </Card>
          </>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  scroll: { padding: 16, paddingBottom: 30 },
  segment: { flexDirection: 'row', backgroundColor: COLORS.white, borderWidth: 1, borderColor: COLORS.slate200, borderRadius: 12, padding: 3, marginBottom: 14 },
  segBtn: { flex: 1, paddingVertical: 8, alignItems: 'center', borderRadius: 9 },
  segActive: { backgroundColor: COLORS.primary },
  segText: { fontSize: 13, fontWeight: '700', color: COLORS.slate600 },
  segTextActive: { color: COLORS.white },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: 10 },
  kpi: { width: '48.4%', alignItems: 'center', paddingVertical: 18 },
  kpiVal: { fontSize: 24, fontWeight: '800', color: COLORS.slate900 },
  kpiLbl: { fontSize: 12, fontWeight: '600', color: COLORS.slate500, marginTop: 3 },
  secTitle: { fontSize: 15, fontWeight: '800', color: COLORS.slate900, marginBottom: 12 },
  barChart: { flexDirection: 'row', alignItems: 'flex-end', justifyContent: 'space-between', height: 120, gap: 6 },
  barCol: { flex: 1, alignItems: 'center', height: '100%', justifyContent: 'flex-end' },
  barCnt: { fontSize: 10, fontWeight: '700', color: COLORS.slate500, marginBottom: 3 },
  barTrack: { width: '70%', height: 78, backgroundColor: COLORS.slate100, borderRadius: 6, justifyContent: 'flex-end', overflow: 'hidden' },
  barFill: { width: '100%', backgroundColor: COLORS.slate900, borderRadius: 6 },
  barLbl: { fontSize: 10.5, fontWeight: '600', color: COLORS.slate600, marginTop: 5 },
  connRow: { flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 9 },
  connName: { width: 82, fontSize: 11.5, fontWeight: '600', color: COLORS.slate700 },
  connTrack: { flex: 1, height: 8, backgroundColor: COLORS.slate100, borderRadius: 99, overflow: 'hidden' },
  connFill: { height: '100%', backgroundColor: COLORS.primary, borderRadius: 99 },
  connPct: { width: 42, fontSize: 11.5, fontWeight: '700', color: COLORS.slate700, textAlign: 'right' },
  empty: { fontSize: 13, color: COLORS.slate500 },
});
