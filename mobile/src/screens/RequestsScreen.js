import React, { useCallback, useState } from 'react';
import { FlatList, RefreshControl, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect } from '@react-navigation/native';
import { requestService } from '../services/requestService';
import { useToast } from '../context/ToastContext';
import { RequestCard } from '../components/RequestCard';
import { PinVerifyModal } from '../components/PinVerifyModal';
import { ReviewModal } from '../components/ReviewModal';
import { EmptyState, ErrorBanner, LoadingView } from '../components/UI';
import { COLORS } from '../theme/colors';
import { extractErrorMessage } from '../utils/formatters';

const STATUS_TABS = ['all', 'pending', 'approved', 'active', 'completed'];

export function RequestsScreen() {
  const toast = useToast();
  const [tab, setTab] = useState('incoming');
  const [statusFilter, setStatusFilter] = useState('all');
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');

  const [pinState, setPinState] = useState({ visible: false, req: null, mode: 'pickup' });
  const [reviewReq, setReviewReq] = useState(null);

  const load = useCallback(
    async (isRefresh = false) => {
      if (isRefresh) setRefreshing(true);
      else setLoading(true);
      setError('');
      try {
        const data =
          tab === 'incoming'
            ? await requestService.listIncoming(statusFilter)
            : await requestService.listOutgoing(statusFilter);
        setItems(data);
      } catch (err) {
        setError(extractErrorMessage(err));
      } finally {
        setLoading(false);
        setRefreshing(false);
      }
    },
    [tab, statusFilter]
  );

  useFocusEffect(
    useCallback(() => {
      load(false);
    }, [load])
  );

  const handleApprove = async (req) => {
    try {
      await requestService.approve(req.id);
      toast.success('Approved! Pickup PIN sent to borrower.');
      load(true);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleDecline = async (req) => {
    try {
      await requestService.decline(req.id);
      toast.info('Request declined.');
      load(true);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleCancel = async (req) => {
    try {
      await requestService.cancel(req.id);
      toast.info('Request cancelled.');
      load(true);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleVerify = async (pin) => {
    if (pinState.mode === 'pickup') {
      await requestService.verifyPickup(pinState.req.id, pin);
      toast.success('Pickup verified! Active session started.');
    } else {
      await requestService.verifyReturn(pinState.req.id, pin);
      toast.success('Return verified! Charger is Available again.');
    }
    load(true);
  };

  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      <View style={styles.header}>
        <Text style={styles.title}>Requests &amp; Sessions</Text>
        <View style={styles.segment}>
          <TouchableOpacity onPress={() => setTab('incoming')} style={[styles.segBtn, tab === 'incoming' && styles.segActive]}>
            <Text style={[styles.segText, tab === 'incoming' && styles.segTextActive]}>Incoming (Lending)</Text>
          </TouchableOpacity>
          <TouchableOpacity onPress={() => setTab('outgoing')} style={[styles.segBtn, tab === 'outgoing' && styles.segActive]}>
            <Text style={[styles.segText, tab === 'outgoing' && styles.segTextActive]}>Outgoing (Borrowing)</Text>
          </TouchableOpacity>
        </View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.pills}>
          {STATUS_TABS.map((s) => (
            <TouchableOpacity key={s} onPress={() => setStatusFilter(s)} style={[styles.pill, statusFilter === s && styles.pillActive]}>
              <Text style={[styles.pillText, statusFilter === s && styles.pillTextActive]}>{s}</Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
      </View>

      {error ? <View style={{ paddingHorizontal: 16 }}><ErrorBanner message={error} onRetry={() => load(false)} /></View> : null}

      {loading && !items.length ? (
        <LoadingView label="Loading requests..." />
      ) : (
        <FlatList
          data={items}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.list}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => load(true)} tintColor={COLORS.primary} />}
          renderItem={({ item }) => (
            <View style={{ marginBottom: 12 }}>
              <RequestCard
                request={item}
                onApprove={handleApprove}
                onDecline={handleDecline}
                onCancel={handleCancel}
                onOpenVerify={(r, mode) => setPinState({ visible: true, req: r, mode })}
                onOpenReview={(r) => setReviewReq(r)}
              />
            </View>
          )}
          ListEmptyComponent={
            <EmptyState
              icon="swap-horizontal-outline"
              title={`No ${statusFilter === 'all' ? '' : statusFilter + ' '}${tab} requests`}
              description={tab === 'incoming' ? 'Borrow requests for your chargers will appear here.' : 'Request a charger from the Explore tab to start.'}
            />
          }
        />
      )}

      <PinVerifyModal
        visible={pinState.visible}
        mode={pinState.mode}
        onClose={() => setPinState({ visible: false, req: null, mode: 'pickup' })}
        onVerify={handleVerify}
      />

      <ReviewModal
        visible={Boolean(reviewReq)}
        request={reviewReq}
        onClose={() => setReviewReq(null)}
        onSubmitted={() => load(true)}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  header: { paddingHorizontal: 16, paddingTop: 12, paddingBottom: 10 },
  title: { fontSize: 24, fontWeight: '800', color: COLORS.slate900, marginBottom: 10 },
  segment: { flexDirection: 'row', backgroundColor: COLORS.white, borderWidth: 1, borderColor: COLORS.slate200, borderRadius: 12, padding: 3 },
  segBtn: { flex: 1, paddingVertical: 8, alignItems: 'center', borderRadius: 9 },
  segActive: { backgroundColor: COLORS.primary },
  segText: { fontSize: 12.5, fontWeight: '700', color: COLORS.slate600 },
  segTextActive: { color: COLORS.white },
  pills: { gap: 7, paddingTop: 10 },
  pill: { borderWidth: 1, borderColor: COLORS.slate200, borderRadius: 99, paddingHorizontal: 12, paddingVertical: 5, backgroundColor: COLORS.white },
  pillActive: { backgroundColor: COLORS.slate900, borderColor: COLORS.slate900 },
  pillText: { fontSize: 12, fontWeight: '700', color: COLORS.slate600, textTransform: 'capitalize' },
  pillTextActive: { color: COLORS.white },
  list: { padding: 16, paddingTop: 4, paddingBottom: 28 },
});
