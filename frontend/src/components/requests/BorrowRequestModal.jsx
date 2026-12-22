import { useEffect, useState } from 'react';
import { ShieldCheck } from 'lucide-react';
import { Modal } from '../common/Modal';
import { CONNECTOR_TYPES, DURATION_OPTIONS, labelFor } from '../../utils/constants';
import { requestService } from '../../services/requestService';
import { extractErrorMessage, formatSharingLabel } from '../../utils/formatters';
import { useToast } from '../../context/ToastContext';

export function BorrowRequestModal({ open, onClose, charger, onSubmitted }) {
  const toast = useToast();
  const [duration, setDuration] = useState(60);
  const [connector, setConnector] = useState('');
  const [message, setMessage] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (open && charger) {
      setConnector(charger.connector_types?.[0] || 'usb_c');
      setDuration(60);
      setMessage('');
      setError('');
    }
  }, [open, charger]);

  if (!charger) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await requestService.create({
        charger_id: charger.id,
        requested_duration_minutes: Number(duration),
        needed_connector: connector,
        message: message.trim() || undefined,
      });
      toast.success('Borrow request sent! Track it under Requests.');
      onSubmitted?.();
      onClose?.();
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title="Request to Borrow"
      subtitle={`${charger.title} · ${formatSharingLabel(charger.sharing_type, charger.price_amount)}`}
      maxWidth="max-w-md"
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <div className="rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700">
            {error}
          </div>
        )}

        <div className="rounded-xl bg-emerald-50 border border-emerald-200/70 p-3 text-xs text-emerald-900 flex gap-2.5">
          <ShieldCheck className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
          <p>
            Once the lender approves, you&apos;ll receive a <strong>4-digit Pickup PIN</strong> and the
            exact meeting instructions for safe handover.
          </p>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1.5">Connector Needed</label>
          <select className="input-field" value={connector} onChange={(e) => setConnector(e.target.value)}>
            {charger.connector_types?.map((c) => (
              <option key={c} value={c}>{labelFor(CONNECTOR_TYPES, c)}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1.5">Desired Duration</label>
          <select className="input-field" value={duration} onChange={(e) => setDuration(e.target.value)}>
            {DURATION_OPTIONS.map((d) => (
              <option key={d.value} value={d.value}>{d.label}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1.5">Message (Optional)</label>
          <textarea
            rows={3}
            className="input-field"
            placeholder="Let the lender know your ETA or device model..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            maxLength={300}
          />
        </div>

        <div className="flex justify-end gap-3 pt-2">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn-primary" disabled={submitting}>
            {submitting ? 'Sending...' : 'Send Borrow Request'}
          </button>
        </div>
      </form>
    </Modal>
  );
}
