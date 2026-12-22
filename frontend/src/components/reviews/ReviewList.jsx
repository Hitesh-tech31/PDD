import { Star } from 'lucide-react';
import { formatDateTime } from '../../utils/formatters';

export function ReviewList({ reviews = [] }) {
  if (!reviews.length) {
    return <p className="text-sm text-slate-500 py-4">No reviews received yet.</p>;
  }
  return (
    <div className="space-y-3">
      {reviews.map((rv) => (
        <div key={rv.id} className="rounded-xl border border-slate-200/80 bg-white p-4 space-y-2">
          <div className="flex items-center justify-between gap-2">
            <div>
              <p className="text-sm font-semibold text-slate-900">{rv.reviewer?.name || 'Community Member'}</p>
              <p className="text-xs text-slate-400">{formatDateTime(rv.created_at)}</p>
            </div>
            <div className="inline-flex items-center gap-0.5 text-amber-500">
              {Array.from({ length: rv.rating }).map((_, idx) => (
                <Star key={idx} className="w-4 h-4 fill-amber-400 text-amber-400" />
              ))}
            </div>
          </div>
          {rv.tags?.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {rv.tags.map((t) => (
                <span key={t} className="rounded-full bg-emerald-50 text-emerald-700 px-2.5 py-0.5 text-xs font-medium">
                  {t}
                </span>
              ))}
            </div>
          )}
          {rv.comment && <p className="text-sm text-slate-600 leading-relaxed">{rv.comment}</p>}
        </div>
      ))}
    </div>
  );
}
