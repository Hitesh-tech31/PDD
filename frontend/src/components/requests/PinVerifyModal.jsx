import { useState } from 'react';
import { KeyRound } from 'lucide-react';
import { Modal } from '../common/Modal';
import { extractErrorMessage } from '../../utils/formatters';

export function PinVerifyModal({ open, onClose, mode = 'pickup', onVerify }) {
  const [pin, setPin] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!/^\d{4}$/.test(pin.trim())) {
      setError('Enter the 4-digit numeric PIN.');
      return;
    }
    setError('');
    setSubmitting(true);
    try {
      await onVerify(pin.trim());
      setPin('');
      onClose?.();
    } catch (err) {
      setError(extractErrorMessage(err, 'Invalid PIN. Please double-check with the borrower.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={mode === 'pickup' ? 'Confirm Handover Pickup' : 'Confirm Charger Return'}
      subtitle={
        mode === 'pickup'
          ? 'Ask the borrower for their 4-digit Pickup PIN to start the active session.'
          : 'Enter the borrower’s 4-digit Return PIN to complete this session and mark the charger available.'
      }
      maxWidth="max-w-sm"
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <div className="rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700">
            {error}
          </div>
        )}
        <div className="flex flex-col items-center">
          <div className="w-11 h-11 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center mb-3">
            <KeyRound className="w-5 h-5" />
          </div>
          <input
            type="text"
            inputMode="numeric"
            maxLength={4}
            placeholder="0000"
            value={pin}
            onChange={(e) => setPin(e.target.value.replace(/\D/g, '').slice(0, 4))}
            className="input-field text-center text-2xl font-bold tracking-[0.6em] max-w-[200px]"
            autoFocus
          />
        </div>
        <div className="flex justify-end gap-3 pt-2">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn-primary" disabled={submitting || pin.length !== 4}>
            {submitting ? 'Verifying...' : mode === 'pickup' ? 'Start Session' : 'Complete Return'}
          </button>
        </div>
      </form>
    </Modal>
  );
}
