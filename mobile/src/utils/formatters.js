export function formatDistance(km) {
  if (km == null || Number.isNaN(Number(km))) return '—';
  const n = Number(km);
  if (n < 1) return `${Math.round(n * 1000)} m`;
  return `${n.toFixed(1)} km`;
}

export function formatSharingLabel(type, amount) {
  if (type === 'free') return 'Free';
  if (type === 'deposit') return `$${Number(amount || 0).toFixed(2)} dep.`;
  return `$${Number(amount || 0).toFixed(2)}/hr`;
}

export function formatDateTime(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '—';
  return d.toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function formatElapsed(startedAt) {
  if (!startedAt) return '00:00:00';
  const start = new Date(startedAt).getTime();
  const diffSec = Math.max(0, Math.floor((Date.now() - start) / 1000));
  const hrs = String(Math.floor(diffSec / 3600)).padStart(2, '0');
  const mins = String(Math.floor((diffSec % 3600) / 60)).padStart(2, '0');
  const secs = String(diffSec % 60).padStart(2, '0');
  return `${hrs}:${mins}:${secs}`;
}

export function extractErrorMessage(err, fallback = 'Something went wrong. Please try again.') {
  if (err?.code === 'ECONNABORTED' || err?.message === 'Network Error') {
    return 'Cannot reach RechargeMe backend. Check Wi-Fi and API Server URL in settings.';
  }
  return (
    err?.response?.data?.error?.message ||
    err?.response?.data?.detail ||
    err?.message ||
    fallback
  );
}
