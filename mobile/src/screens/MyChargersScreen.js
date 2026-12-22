import React, { useCallback, useEffect, useState } from 'react';
import { Alert, FlatList, RefreshControl, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect } from '@react-navigation/native';
import { chargerService } from '../services/chargerService';
import { useToast } from '../context/ToastContext';
import { ChargerCard } from '../components/ChargerCard';
import { ChargerFormModal } from '../components/ChargerFormModal';
import { Button, EmptyState, ErrorBanner, LoadingView } from '../components/UI';
import { COLORS } from '../theme/colors';
import { extractErrorMessage } from '../utils/formatters';

export function MyChargersScreen({ route, navigation }) {
  const toast = useToast();
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [editItem, setEditItem] = useState(null);

  const load = useCallback(async (isRefresh = false) => {
    if (isRefresh) setRefreshing(true);
    else setLoading(true);
    setError('');
    try {
      const data = await chargerService.listMine();
      setItems(data);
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

  useEffect(() => {
    if (route.params?.openCreate) {
      setEditItem(null);
      setModalOpen(true);
      navigation.setParams({ openCreate: undefined });
    }
  }, [route.params?.openCreate, navigation]);

  const toggleStatus = async (charger) => {
    if (charger.status === 'in_use') {
      toast.info('Cannot change status during an active borrowing session.');
      return;
    }
    const next = charger.status === 'available' ? 'offline' : 'available';
    try {
      await chargerService.updateStatus(charger.id, next);
      toast.success(`Marked ${next}.`);
      load(true);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const confirmDelete = (charger) => {
    Alert.alert(
      'Delete Recharge Point?',
      `Remove "${charger.title}" and cancel any pending requests?`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => {
            try {
              await chargerService.remove(charger.id);
              toast.success('Recharge point deleted.');
              load(true);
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
      <View style={styles.header}>
        <View style={{ flex: 1 }}>
          <Text style={styles.title}>My Chargers</Text>
          <Text style={styles.sub}>Manage your shared power banks &amp; chargers.</Text>
        </View>
        <Button small title="Add" icon="add" onPress={() => { setEditItem(null); setModalOpen(true); }} />
      </View>

      {error ? <View style={{ paddingHorizontal: 16 }}><ErrorBanner message={error} onRetry={() => load(false)} /></View> : null}

      {loading && !items.length ? (
        <LoadingView label="Loading your listings..." />
      ) : (
        <FlatList
          data={items}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.list}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => load(true)} tintColor={COLORS.primary} />}
          renderItem={({ item }) => (
            <View style={{ marginBottom: 12 }}>
              <ChargerCard
                charger={item}
                isOwner
                footer={
                  <View style={styles.actions}>
                    <Button
                      small
                      variant={item.status === 'available' ? 'primary' : 'secondary'}
                      title={item.status === 'available' ? 'Online' : item.status === 'in_use' ? 'In Use' : 'Offline'}
                      disabled={item.status === 'in_use'}
                      onPress={() => toggleStatus(item)}
                    />
                    <Button small variant="secondary" icon="create-outline" title="Edit" onPress={() => { setEditItem(item); setModalOpen(true); }} />
                    <Button small variant="danger" icon="trash-outline" title="" onPress={() => confirmDelete(item)} />
                  </View>
                }
              />
            </View>
          )}
          ListEmptyComponent={
            <EmptyState
              title="No recharge points yet"
              description="Share a spare power bank or charger in 30 seconds."
              action={<Button title="Create Recharge Point" icon="add" onPress={() => { setEditItem(null); setModalOpen(true); }} />}
            />
          }
        />
      )}

      <ChargerFormModal
        visible={modalOpen}
        initialData={editItem}
        onClose={() => setModalOpen(false)}
        onSaved={() => load(true)}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.bg },
  header: { flexDirection: 'row', alignItems: 'center', paddingHorizontal: 16, paddingTop: 12, paddingBottom: 12, gap: 10 },
  title: { fontSize: 24, fontWeight: '800', color: COLORS.slate900 },
  sub: { fontSize: 12.5, color: COLORS.slate500, marginTop: 1 },
  list: { padding: 16, paddingTop: 4, paddingBottom: 28 },
  actions: { flexDirection: 'row', alignItems: 'center', gap: 6 },
});
