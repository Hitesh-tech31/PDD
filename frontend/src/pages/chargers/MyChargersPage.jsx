import { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Plus, Edit3, Trash2, Power, BatteryCharging } from 'lucide-react';
import { chargerService } from '../../services/chargerService';
import { useToast } from '../../context/ToastContext';
import { ChargerCard } from '../../components/chargers/ChargerCard';
import { ChargerFormModal } from '../../components/chargers/ChargerFormModal';
import { ConfirmModal } from '../../components/common/Modal';
import { EmptyState, ErrorBanner, LoadingSpinner } from '../../components/common/UIComponents';
import { extractErrorMessage } from '../../utils/formatters';

export function MyChargersPage() {
  const toast = useToast();
  const [searchParams, setSearchParams] = useSearchParams();
  const [chargers, setChargers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [formOpen, setFormOpen] = useState(false);
  const [editItem, setEditItem] = useState(null);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    if (searchParams.get('new') === '1') {
      setEditItem(null);
      setFormOpen(true);
      searchParams.delete('new');
      setSearchParams(searchParams, { replace: true });
    }
  }, [searchParams, setSearchParams]);

  const loadChargers = useCallback(async () => {
    setError('');
    setLoading(true);
    try {
      const data = await chargerService.listMine();
      setChargers(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadChargers();
  }, [loadChargers]);

  const handleToggleStatus = async (charger) => {
    if (charger.status === 'in_use') {
      toast.info('Cannot toggle availability while an active borrowing session is running.');
      return;
    }
    const next = charger.status === 'available' ? 'offline' : 'available';
    try {
      await chargerService.updateStatus(charger.id, next);
      toast.success(`Listing marked ${next}.`);
      loadChargers();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await chargerService.remove(deleteTarget.id);
      toast.success('Listing deleted.');
      setDeleteTarget(null);
      loadChargers();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">My Chargers & Power Banks</h1>
          <p className="text-sm text-slate-500 mt-1">
            Publish spare power banks, wall adapters, or cafe charging stations.
          </p>
        </div>
        <button
          onClick={() => {
            setEditItem(null);
            setFormOpen(true);
          }}
          className="btn-primary"
        >
          <Plus className="w-4 h-4" /> Add Listing
        </button>
      </div>

      <ErrorBanner message={error} onRetry={loadChargers} />

      {loading ? (
        <LoadingSpinner label="Loading your listings..." />
      ) : !chargers.length ? (
        <EmptyState
          icon={BatteryCharging}
          title="No chargers listed yet"
          description="Share a spare power bank or fast charger with people nearby and build your community trust score."
          action={
            <button onClick={() => { setEditItem(null); setFormOpen(true); }} className="btn-primary">
              <Plus className="w-4 h-4" /> List Your First Charger
            </button>
          }
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {chargers.map((c) => (
            <ChargerCard
              key={c.id}
              charger={c}
              actions={
                <div className="flex items-center gap-1.5" onClick={(e) => e.stopPropagation()}>
                  <button
                    onClick={() => handleToggleStatus(c)}
                    disabled={c.status === 'in_use'}
                    className={`btn-secondary !py-1.5 !px-2.5 !text-xs ${
                      c.status === 'available' ? 'text-emerald-700 border-emerald-200 bg-emerald-50' : ''
                    }`}
                    title="Toggle Availability"
                  >
                    <Power className="w-3.5 h-3.5" />
                    {c.status === 'available' ? 'Online' : c.status === 'in_use' ? 'In Use' : 'Offline'}
                  </button>
                  <button
                    onClick={() => {
                      setEditItem(c);
                      setFormOpen(true);
                    }}
                    className="btn-secondary !py-1.5 !px-2.5 !text-xs"
                    title="Edit Listing"
                  >
                    <Edit3 className="w-3.5 h-3.5" />
                  </button>
                  <button
                    onClick={() => setDeleteTarget(c)}
                    className="btn-secondary !py-1.5 !px-2.5 !text-xs text-rose-600 hover:bg-rose-50"
                    title="Delete Listing"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              }
            />
          ))}
        </div>
      )}

      <ChargerFormModal
        open={formOpen}
        onClose={() => setFormOpen(false)}
        initialData={editItem}
        onSaved={loadChargers}
      />

      <ConfirmModal
        open={Boolean(deleteTarget)}
        onClose={() => setDeleteTarget(null)}
        onConfirm={handleDelete}
        title="Delete Charger Listing?"
        message={`This will permanently remove "${deleteTarget?.title}" and cancel any pending requests for it.`}
        confirmLabel="Delete"
        danger
        loading={deleting}
      />
    </div>
  );
}
