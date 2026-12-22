import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeftRight, MapPin } from 'lucide-react';
import { requestService } from '../../services/requestService';
import { useToast } from '../../context/ToastContext';
import { RequestCard } from '../../components/requests/RequestCard';
import { PinVerifyModal } from '../../components/requests/PinVerifyModal';
import { ReviewModal } from '../../components/reviews/ReviewModal';
import { EmptyState, ErrorBanner, LoadingSpinner } from '../../components/common/UIComponents';
import { extractErrorMessage } from '../../utils/formatters';

const STATUS_TABS = ['all', 'pending', 'approved', 'active', 'completed', 'declined', 'cancelled'];

export function RequestsPage() {
  const toast = useToast();
  const [tab, setTab] = useState('incoming'); // 'incoming' | 'outgoing'
  const [statusFilter, setStatusFilter] = useState('all');
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [verifyState, setVerifyState] = useState({ open: false, request: null, mode: 'pickup' });
  const [reviewTarget, setReviewTarget] = useState(null);

  const loadRequests = useCallback(async () => {
    setError('');
    setLoading(true);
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
    }
  }, [tab, statusFilter]);

  useEffect(() => {
    loadRequests();
  }, [loadRequests]);

  const handleApprove = async (req) => {
    try {
      await requestService.approve(req.id);
      toast.success('Request approved! A 4-digit Pickup PIN has been sent to the borrower.');
      loadRequests();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleDecline = async (req) => {
    try {
      await requestService.decline(req.id);
      toast.info('Request declined.');
      loadRequests();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleCancel = async (req) => {
    try {
      await requestService.cancel(req.id);
      toast.info('Request cancelled.');
      loadRequests();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleVerifyPin = async (pin) => {
    const { request, mode } = verifyState;
    if (mode === 'pickup') {
      await requestService.verifyPickup(request.id, pin);
      toast.success('Pickup verified! Active session started.');
    } else {
      await requestService.verifyReturn(request.id, pin);
      toast.success('Return verified! Charger is marked Available again.');
    }
    loadRequests();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">Borrow Requests & Sessions</h1>
          <p className="text-sm text-slate-500 mt-1">
            Approve requests, verify pickup/return PINs, and rate completed exchanges.
          </p>
        </div>

        <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1">
          <button
            onClick={() => setTab('incoming')}
            className={`rounded-lg px-4 py-2 text-sm font-semibold transition ${
              tab === 'incoming' ? 'bg-emerald-500 text-white' : 'text-slate-600 hover:bg-slate-50'
            }`}
          >
            Incoming (Lending)
          </button>
          <button
            onClick={() => setTab('outgoing')}
            className={`rounded-lg px-4 py-2 text-sm font-semibold transition ${
              tab === 'outgoing' ? 'bg-emerald-500 text-white' : 'text-slate-600 hover:bg-slate-50'
            }`}
          >
            Outgoing (Borrowing)
          </button>
        </div>
      </div>

      {/* Status Filter Pills */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {STATUS_TABS.map((st) => (
          <button
            key={st}
            onClick={() => setStatusFilter(st)}
            className={`rounded-full px-3.5 py-1.5 text-xs font-semibold capitalize shrink-0 border transition ${
              statusFilter === st
                ? 'bg-slate-900 text-white border-slate-900'
                : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
            }`}
          >
            {st}
          </button>
        ))}
      </div>

      <ErrorBanner message={error} onRetry={loadRequests} />

      {loading ? (
        <LoadingSpinner label="Loading requests..." />
      ) : !items.length ? (
        <EmptyState
          icon={ArrowLeftRight}
          title={`No ${statusFilter !== 'all' ? statusFilter : ''} ${tab} requests`}
          description={
            tab === 'incoming'
              ? 'When someone requests one of your listed chargers, it will appear here.'
              : 'Explore nearby chargers and submit a borrow request to get started.'
          }
          action={
            tab === 'outgoing' ? (
              <Link to="/explore" className="btn-primary">
                <MapPin className="w-4 h-4" /> Explore Nearby Map
              </Link>
            ) : null
          }
        />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          {items.map((req) => (
            <RequestCard
              key={req.id}
              request={req}
              onApprove={handleApprove}
              onDecline={handleDecline}
              onCancel={handleCancel}
              onOpenVerify={(r, mode) => setVerifyState({ open: true, request: r, mode })}
              onOpenReview={(r) => setReviewTarget(r)}
            />
          ))}
        </div>
      )}

      <PinVerifyModal
        open={verifyState.open}
        onClose={() => setVerifyState({ open: false, request: null, mode: 'pickup' })}
        mode={verifyState.mode}
        onVerify={handleVerifyPin}
      />

      <ReviewModal
        open={Boolean(reviewTarget)}
        onClose={() => setReviewTarget(null)}
        request={reviewTarget}
        onSubmitted={loadRequests}
      />
    </div>
  );
}
