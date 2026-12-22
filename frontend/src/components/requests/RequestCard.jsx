import { MapPin, Clock, Phone, KeyRound, Star, Zap } from 'lucide-react';
import { CONNECTOR_TYPES, labelFor } from '../../utils/constants';
import { formatDateTime } from '../../utils/formatters';
import { StatusBadge } from '../common/UIComponents';
import { useElapsedTimer } from '../../hooks/useElapsedTimer';

export function RequestCard({
  request,
  onApprove,
  onDecline,
  onCancel,
  onOpenVerify,
  onOpenReview,
}) {
  const isLender = request.viewer_role === 'lender';
  const counterparty = isLender ? request.borrower : request.lender;
  const elapsed = useElapsedTimer(request.started_at, request.status === 'active');

  return (
    <article className="card p-5 space-y-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-1.5">
            <StatusBadge status={request.status} />
            <span className="text-xs font-medium text-slate-500">
              {isLender ? 'Incoming Request' : 'Outgoing Request'}
            </span>
          </div>
          <h3 className="text-base font-bold text-slate-900">{request.charger?.title || 'Charger'}</h3>
          <p className="text-xs text-slate-500 mt-0.5 flex flex-wrap items-center gap-x-3 gap-y-1">
            <span className="inline-flex items-center gap-1">
              <Zap className="w-3.5 h-3.5 text-emerald-600" />
              {labelFor(CONNECTOR_TYPES, request.needed_connector)}
            </span>
            <span className="inline-flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" />
              {request.requested_duration_minutes} min
            </span>
            <span>Requested {formatDateTime(request.created_at)}</span>
          </p>
        </div>

        {request.status === 'active' && (
          <div className="rounded-xl bg-emerald-50 border border-emerald-200 px-3.5 py-2 text-right">
            <p className="text-[10px] font-bold uppercase tracking-wider text-emerald-700">Elapsed Time</p>
            <p className="font-mono text-lg font-extrabold text-emerald-900">{elapsed}</p>
          </div>
        )}
      </div>

      {/* Counterparty */}
      {counterparty && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-slate-50 px-3.5 py-2.5 text-sm">
          <div>
            <span className="text-xs text-slate-500">{isLender ? 'Borrower:' : 'Lender:'} </span>
            <span className="font-semibold text-slate-900">{counterparty.name}</span>
            <span className="ml-2 inline-flex items-center gap-0.5 text-xs font-semibold text-amber-600">
              <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-400" />
              {counterparty.total_reviews > 0 ? counterparty.trust_score.toFixed(1) : 'New'}
            </span>
          </div>
          {counterparty.phone && (
            <a
              href={`tel:${counterparty.phone}`}
              className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 hover:underline"
            >
              <Phone className="w-3.5 h-3.5" /> {counterparty.phone}
            </a>
          )}
        </div>
      )}

      {request.message && (
        <p className="text-sm text-slate-600 italic bg-slate-50/60 border-l-2 border-emerald-400 pl-3 py-1">
          &ldquo;{request.message}&rdquo;
        </p>
      )}

      {/* Private Meeting Instructions revealed after approval */}
      {request.charger?.meeting_instructions && (
        <div className="rounded-xl bg-sky-50 border border-sky-200 p-3.5 text-xs text-sky-900 space-y-1">
          <p className="font-bold flex items-center gap-1.5">
            <MapPin className="w-3.5 h-3.5 text-sky-600" /> Exact Meeting Instructions (Unlocked)
          </p>
          <p className="leading-relaxed">{request.charger.meeting_instructions}</p>
        </div>
      )}

      {/* Handover PIN display for borrower */}
      {!isLender && request.pickup_pin && (
        <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-4 flex items-center justify-between gap-3">
          <div>
            <p className="text-xs font-bold text-emerald-900 flex items-center gap-1.5">
              <KeyRound className="w-4 h-4 text-emerald-600" /> Your 4-Digit Pickup PIN
            </p>
            <p className="text-xs text-emerald-700 mt-0.5">
              Share this with the lender when you pick up the charger.
            </p>
          </div>
          <span className="font-mono text-2xl font-extrabold tracking-[0.25em] text-emerald-900 bg-white border border-emerald-200 rounded-xl px-4 py-1.5">
            {request.pickup_pin}
          </span>
        </div>
      )}

      {!isLender && request.return_pin && (
        <div className="rounded-xl bg-amber-50 border border-amber-200 p-4 flex items-center justify-between gap-3">
          <div>
            <p className="text-xs font-bold text-amber-900 flex items-center gap-1.5">
              <KeyRound className="w-4 h-4 text-amber-600" /> Your 4-Digit Return PIN
            </p>
            <p className="text-xs text-amber-800 mt-0.5">
              Share this with the lender when returning the charger to close the session.
            </p>
          </div>
          <span className="font-mono text-2xl font-extrabold tracking-[0.25em] text-amber-900 bg-white border border-amber-200 rounded-xl px-4 py-1.5">
            {request.return_pin}
          </span>
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex flex-wrap items-center justify-end gap-2 pt-2 border-t border-slate-100">
        {isLender && request.status === 'pending' && (
          <>
            <button onClick={() => onDecline?.(request)} className="btn-secondary !py-1.5 !px-3.5 !text-xs">
              Decline
            </button>
            <button onClick={() => onApprove?.(request)} className="btn-primary !py-1.5 !px-3.5 !text-xs">
              Approve Request
            </button>
          </>
        )}
        {isLender && request.status === 'approved' && (
          <>
            <button onClick={() => onDecline?.(request)} className="btn-secondary !py-1.5 !px-3.5 !text-xs">
              Cancel
            </button>
            <button onClick={() => onOpenVerify?.(request, 'pickup')} className="btn-primary !py-1.5 !px-3.5 !text-xs">
              <KeyRound className="w-3.5 h-3.5" /> Verify Pickup PIN
            </button>
          </>
        )}
        {isLender && request.status === 'active' && (
          <button onClick={() => onOpenVerify?.(request, 'return')} className="btn-primary !py-1.5 !px-3.5 !text-xs">
            <KeyRound className="w-3.5 h-3.5" /> Verify Return PIN
          </button>
        )}
        {!isLender && (request.status === 'pending' || request.status === 'approved') && (
          <button onClick={() => onCancel?.(request)} className="btn-secondary !py-1.5 !px-3.5 !text-xs text-rose-600">
            Cancel Request
          </button>
        )}
        {request.status === 'completed' && !request.reviewed_by_me && (
          <button onClick={() => onOpenReview?.(request)} className="btn-primary !py-1.5 !px-3.5 !text-xs">
            <Star className="w-3.5 h-3.5" /> Rate Exchange
          </button>
        )}
        {request.status === 'completed' && request.reviewed_by_me && (
          <span className="text-xs font-semibold text-emerald-700 inline-flex items-center gap-1">
            <Star className="w-3.5 h-3.5 fill-emerald-500 text-emerald-500" /> Reviewed
          </span>
        )}
      </div>
    </article>
  );
}
