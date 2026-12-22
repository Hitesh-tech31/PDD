import { Zap } from 'lucide-react';

export function Logo({ size = 'md', dark = false }) {
  const box = size === 'sm' ? 'w-7 h-7 rounded-lg' : 'w-9 h-9 rounded-xl';
  const icon = size === 'sm' ? 'w-4 h-4' : 'w-5 h-5';
  const text = size === 'sm' ? 'text-base' : 'text-lg';
  return (
    <span className="inline-flex items-center gap-2.5 select-none">
      <span className={`${box} bg-emerald-500 text-white inline-flex items-center justify-center shadow-sm`}>
        <Zap className={icon} fill="currentColor" strokeWidth={1.8} />
      </span>
      <span className={`${text} font-extrabold tracking-tight ${dark ? 'text-white' : 'text-slate-900'}`}>
        Recharge<span className="text-emerald-500">Me</span>
      </span>
    </span>
  );
}

export function StatusBadge({ status }) {
  const map = {
    available: { label: 'Available', cls: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
    in_use: { label: 'In Use', cls: 'bg-amber-50 text-amber-700 border-amber-200' },
    offline: { label: 'Offline', cls: 'bg-slate-100 text-slate-600 border-slate-200' },
    pending: { label: 'Pending', cls: 'bg-amber-50 text-amber-700 border-amber-200' },
    approved: { label: 'Approved · Ready for Pickup', cls: 'bg-sky-50 text-sky-700 border-sky-200' },
    active: { label: 'Active Session', cls: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
    completed: { label: 'Completed', cls: 'bg-slate-100 text-slate-700 border-slate-200' },
    declined: { label: 'Declined', cls: 'bg-rose-50 text-rose-700 border-rose-200' },
    cancelled: { label: 'Cancelled', cls: 'bg-slate-100 text-slate-500 border-slate-200' },
  };
  const cfg = map[status] || { label: status, cls: 'bg-slate-100 text-slate-600 border-slate-200' };
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold ${cfg.cls}`}>
      <span className="w-1.5 h-1.5 rounded-full bg-current" />
      {cfg.label}
    </span>
  );
}

export function LoadingSpinner({ label = 'Loading...' }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 gap-3 text-slate-500">
      <div className="w-8 h-8 rounded-full border-2 border-emerald-500 border-t-transparent animate-spin" />
      <p className="text-sm font-medium">{label}</p>
    </div>
  );
}

export function ErrorBanner({ message, onRetry }) {
  if (!message) return null;
  return (
    <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800 flex items-center justify-between gap-4">
      <span>{message}</span>
      {onRetry && (
        <button onClick={onRetry} className="text-xs font-semibold underline hover:text-rose-950 shrink-0">
          Retry
        </button>
      )}
    </div>
  );
}

export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="card p-10 text-center flex flex-col items-center justify-center">
      {Icon && (
        <div className="w-12 h-12 rounded-2xl bg-slate-100 text-slate-400 flex items-center justify-center mb-3">
          <Icon className="w-6 h-6" />
        </div>
      )}
      <h3 className="text-base font-bold text-slate-900">{title}</h3>
      <p className="text-sm text-slate-500 mt-1 max-w-md">{description}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}
