import { MapPin, Star, Zap, Cable, Clock, Navigation } from 'lucide-react';
import { CONNECTOR_TYPES, DEVICE_TYPES, labelFor } from '../../utils/constants';
import { formatDistance, formatSharingLabel } from '../../utils/formatters';
import { StatusBadge } from '../common/UIComponents';

export function ChargerCard({
  charger,
  selected,
  isOwner = false,
  onSelect,
  onRequest,
  onShowRoute,
  actions,
}) {
  return (
    <article
      onClick={() => onSelect?.(charger)}
      className={`card p-4 sm:p-5 transition cursor-pointer hover:shadow-elevated ${
        selected ? 'ring-2 ring-emerald-500 border-emerald-300' : ''
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 flex-wrap mb-1.5">
            <StatusBadge status={charger.status} />
            {isOwner && (
              <span className="rounded-full bg-sky-50 border border-sky-200 px-2 py-0.5 text-[11px] font-semibold text-sky-700">
                Your Listing
              </span>
            )}
            <span className="text-xs font-medium text-slate-500">
              {labelFor(DEVICE_TYPES, charger.device_type)}
            </span>
          </div>
          <h3 className="font-bold text-slate-900 text-base truncate">{charger.title}</h3>
          <p className="text-xs text-slate-500 flex items-center gap-1 mt-1">
            <MapPin className="w-3.5 h-3.5 shrink-0 text-emerald-600" />
            <span className="truncate">
              {charger.area_label}
              {!charger.location?.is_exact && ' · approx. location'}
            </span>
          </p>
        </div>
        <div className="text-right shrink-0">
          <p className="text-sm font-bold text-emerald-700">
            {formatSharingLabel(charger.sharing_type, charger.price_amount)}
          </p>
          {charger.distance_km != null && (
            <p className="text-xs text-slate-500 mt-0.5">
              {formatDistance(charger.distance_km)} · {charger.walking_eta_minutes || 1}m walk
            </p>
          )}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2 mt-3.5">
        <span className="inline-flex items-center gap-1 rounded-lg bg-slate-100 px-2 py-1 text-xs font-semibold text-slate-700">
          <Zap className="w-3 h-3 text-amber-500" />
          {charger.wattage}W
        </span>
        {charger.capacity_mah && (
          <span className="rounded-lg bg-slate-100 px-2 py-1 text-xs font-medium text-slate-700">
            {charger.capacity_mah.toLocaleString()} mAh
          </span>
        )}
        {charger.cable_included && (
          <span className="inline-flex items-center gap-1 rounded-lg bg-emerald-50 px-2 py-1 text-xs font-medium text-emerald-700">
            <Cable className="w-3 h-3" /> Cable included
          </span>
        )}
        {charger.connector_types?.map((c) => (
          <span
            key={c}
            className="rounded-lg border border-slate-200 bg-white px-2 py-0.5 text-xs font-medium text-slate-600"
          >
            {labelFor(CONNECTOR_TYPES, c)}
          </span>
        ))}
      </div>

      <div className="flex items-center justify-between gap-3 mt-4 pt-3.5 border-t border-slate-100">
        <div className="flex items-center gap-2 text-xs text-slate-600 min-w-0">
          {charger.owner ? (
            <>
              <span className="font-semibold text-slate-800 truncate">{charger.owner.name}</span>
              <span className="inline-flex items-center gap-0.5 text-amber-600 font-semibold shrink-0">
                <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-400" />
                {charger.owner.total_reviews > 0 ? charger.owner.trust_score.toFixed(1) : 'New'}
              </span>
            </>
          ) : (
            <span className="inline-flex items-center gap-1 text-slate-500">
              <Clock className="w-3.5 h-3.5" /> {charger.available_hours}
            </span>
          )}
        </div>

        {actions ? (
          actions
        ) : (
          <div className="flex items-center gap-2 shrink-0" onClick={(e) => e.stopPropagation()}>
            {onShowRoute && !isOwner && (
              <button
                onClick={() => onShowRoute(charger)}
                className="btn-secondary !py-1.5 !px-3 !text-xs"
              >
                <Navigation className="w-3.5 h-3.5" /> Route
              </button>
            )}
            {onRequest && !isOwner && (
              <button
                onClick={() => onRequest(charger)}
                disabled={charger.status !== 'available'}
                className="btn-primary !py-1.5 !px-3.5 !text-xs"
              >
                {charger.status === 'available' ? 'Request' : 'In Use'}
              </button>
            )}
          </div>
        )}
      </div>
    </article>
  );
}
