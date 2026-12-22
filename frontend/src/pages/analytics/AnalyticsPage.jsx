import { useCallback, useEffect, useState } from 'react';
import { BatteryCharging, Clock, Leaf, Zap, TrendingUp } from 'lucide-react';
import { analyticsService } from '../../services/analyticsService';
import {
  SessionsTrendChart,
  ConnectorPieChart,
  PeakHoursChart,
  DayOfWeekChart,
  TrustTrendChart,
} from '../../components/charts/AnalyticsCharts';
import { ErrorBanner, LoadingSpinner } from '../../components/common/UIComponents';
import { extractErrorMessage } from '../../utils/formatters';

export function AnalyticsPage() {
  const [scope, setScope] = useState('personal');
  const [granularity, setGranularity] = useState('weekly');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');

  const [overview, setOverview] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [connectors, setConnectors] = useState([]);
  const [peaks, setPeaks] = useState({ by_hour: [], by_day: [] });
  const [impact, setImpact] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadAnalytics = useCallback(async () => {
    setError('');
    setLoading(true);
    try {
      const params = {
        scope,
        start_date: startDate ? `${startDate}T00:00:00Z` : undefined,
        end_date: endDate ? `${endDate}T23:59:59Z` : undefined,
      };
      const [ov, ses, con, pk, imp] = await Promise.all([
        analyticsService.getOverview(params),
        analyticsService.getSessions({ ...params, granularity }),
        analyticsService.getConnectors(params),
        analyticsService.getPeakHours(params),
        analyticsService.getImpact(params),
      ]);
      setOverview(ov);
      setSessions(ses.series || []);
      setConnectors(con.distribution || []);
      setPeaks(pk);
      setImpact(imp);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [scope, granularity, startDate, endDate]);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">Power-Sharing Analytics</h1>
          <p className="text-sm text-slate-500 mt-1">
            Live metrics aggregated directly from MongoDB charging sessions and reviews.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1">
            <button
              onClick={() => setScope('personal')}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                scope === 'personal' ? 'bg-emerald-500 text-white' : 'text-slate-600'
              }`}
            >
              My Activity
            </button>
            <button
              onClick={() => setScope('community')}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                scope === 'community' ? 'bg-emerald-500 text-white' : 'text-slate-600'
              }`}
            >
              Community
            </button>
          </div>
          <input
            type="date"
            className="input-field !w-auto !py-1.5 !text-xs"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            aria-label="Start date"
          />
          <input
            type="date"
            className="input-field !w-auto !py-1.5 !text-xs"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            aria-label="End date"
          />
        </div>
      </div>

      <ErrorBanner message={error} onRetry={loadAnalytics} />

      {loading ? (
        <LoadingSpinner label="Aggregating live analytics..." />
      ) : (
        <>
          {/* KPI Row */}
          <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
            <div className="card p-4">
              <p className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
                <BatteryCharging className="w-4 h-4 text-emerald-600" /> Battery Rescues
              </p>
              <p className="text-2xl font-extrabold text-slate-900 mt-2">{impact?.total_battery_rescues ?? 0}</p>
            </div>
            <div className="card p-4">
              <p className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
                <Zap className="w-4 h-4 text-amber-500" /> Est. kWh Shared
              </p>
              <p className="text-2xl font-extrabold text-slate-900 mt-2">{overview?.estimated_kwh_shared ?? 0}</p>
            </div>
            <div className="card p-4">
              <p className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
                <Clock className="w-4 h-4 text-sky-600" /> Avg Duration
              </p>
              <p className="text-2xl font-extrabold text-slate-900 mt-2">{overview?.avg_session_duration_minutes ?? 0}m</p>
            </div>
            <div className="card p-4">
              <p className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
                <TrendingUp className="w-4 h-4 text-indigo-600" /> Avg Response
              </p>
              <p className="text-2xl font-extrabold text-slate-900 mt-2">{overview?.avg_lender_response_minutes ?? 0}m</p>
            </div>
            <div className="card p-4">
              <p className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
                <Leaf className="w-4 h-4 text-emerald-600" /> Est. CO₂ Saved
              </p>
              <p className="text-2xl font-extrabold text-slate-900 mt-2">{impact?.estimated_co2_kg_saved ?? 0} kg</p>
            </div>
          </div>

          {/* Trend + Connector Demand */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="card p-5 lg:col-span-8">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
                <h2 className="text-base font-bold text-slate-900">Charging Session Trends</h2>
                <div className="inline-flex rounded-lg border border-slate-200 p-0.5 text-xs">
                  {['daily', 'weekly', 'monthly'].map((g) => (
                    <button
                      key={g}
                      onClick={() => setGranularity(g)}
                      className={`rounded-md px-2.5 py-1 font-semibold capitalize ${
                        granularity === g ? 'bg-slate-900 text-white' : 'text-slate-600'
                      }`}
                    >
                      {g}
                    </button>
                  ))}
                </div>
              </div>
              <SessionsTrendChart data={sessions} />
            </div>

            <div className="card p-5 lg:col-span-4">
              <h2 className="text-base font-bold text-slate-900 mb-4">Connector Demand</h2>
              <ConnectorPieChart data={connectors} />
            </div>
          </div>

          {/* Peak Hours + Day of Week + Trust Trend */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="card p-5">
              <h2 className="text-base font-bold text-slate-900 mb-3">Peak Borrowing Hours (UTC)</h2>
              <PeakHoursChart data={peaks.by_hour || []} />
            </div>
            <div className="card p-5">
              <h2 className="text-base font-bold text-slate-900 mb-3">Activity by Day of Week</h2>
              <DayOfWeekChart data={peaks.by_day || []} />
            </div>
            <div className="card p-5">
              <h2 className="text-base font-bold text-slate-900 mb-3">Trust Rating Trend</h2>
              <TrustTrendChart data={impact?.trust_rating_trend || []} />
            </div>
          </div>
        </>
      )}
    </div>
  );
}
