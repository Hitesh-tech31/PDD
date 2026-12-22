import { Link } from 'react-router-dom';
import { KeyRound, MapPin, ArrowRight, Zap } from 'lucide-react';
import { useElapsedTimer } from '../../hooks/useElapsedTimer';
import { StatusBadge } from '../common/UIComponents';

export function ActiveSessionCard({ session }) {
  const elapsed = useElapsedTimer(session?.started_at, session?.status === 'active');

  if (!session) {
    return (
      <div className="card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-gradient-to-br from-emerald-50 via-white to-teal-50/40">
        <div>
          <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700 mb-1">
            <Zap className="w-3.5 h-3.5" /> No Active Session
          </span>
          <h3 className="text-lg font-bold text-slate-900">Need a quick battery boost?</h3>
          <p className="text-sm text-slate-600 mt-0.5">
            Find verified chargers and power banks near you on the live map.
          </p>
        </div>
        <Link to="/explore" className="btn-primary shrink-0">
          Find Nearby Power <ArrowRight className="w-4 h-4" />
        </Link>
      </div>
    );
  }

  const isBorrower = session.viewer_role === 'borrower';
  const pin = session.status === 'approved' ? session.pickup_pin : session.return_pin;

  return (
    <div className="card p-6 bg-gradient-to-br from-slate-900 to-slate-800 text-white border-0 shadow-elevated">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1.5">
          <StatusBadge status={session.status} />
          <h3 className="text-xl font-bold">{session.charger?.title}</h3>
          <p className="text-sm text-slate-300 flex items-center gap-1.5">
            <MapPin className="w-4 h-4 text-emerald-400" />
            {session.charger?.meeting_instructions || session.charger?.area_label}
          </p>
        </div>

        <div className="flex items-center gap-4">
          {session.status === 'active' && (
            <div className="text-right">
              <p className="text-[11px] uppercase tracking-wider text-slate-400 font-semibold">Elapsed</p>
              <p className="font-mono text-2xl font-extrabold text-emerald-400">{elapsed}</p>
            </div>
          )}
          {isBorrower && pin && (
            <div className="rounded-xl bg-white/10 border border-white/15 px-4 py-2 text-center">
              <p className="text-[10px] uppercase tracking-wider text-emerald-300 font-bold">
                {session.status === 'approved' ? 'Pickup PIN' : 'Return PIN'}
              </p>
              <p className="font-mono text-2xl font-extrabold tracking-[0.2em]">{pin}</p>
            </div>
          )}
        </div>
      </div>

      <div className="mt-5 pt-4 border-t border-white/10 flex items-center justify-between gap-3">
        <p className="text-xs text-slate-300">
          Role: <strong className="text-white capitalize">{session.viewer_role}</strong>
        </p>
        <Link to="/requests" className="inline-flex items-center gap-1.5 text-sm font-semibold text-emerald-400 hover:text-emerald-300">
          <KeyRound className="w-4 h-4" />
          Manage Session <ArrowRight className="w-4 h-4" />
        </Link>
      </div>
    </div>
  );
}
