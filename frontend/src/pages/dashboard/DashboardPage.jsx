import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  BatteryCharging,
  MapPin,
  Star,
  Sparkles,
  Power,
  ArrowRight,
  Clock,
  Inbox,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { analyticsService } from '../../services/analyticsService';
import { chargerService } from '../../services/chargerService';
import { ActiveSessionCard } from '../../components/dashboard/ActiveSessionCard';
import { WeeklyActivityChart, ConnectorPieChart } from '../../components/charts/AnalyticsCharts';
import { ErrorBanner, LoadingSpinner, StatusBadge } from '../../components/common/UIComponents';
import { extractErrorMessage, formatDateTime } from '../../utils/formatters';

export function DashboardPage() {
  const { user } = useAuth();
  const toast = useToast();
  const [summary, setSummary] = useState(null);
  const [activeSession, setActiveSession] = useState(null);
  const [recent, setRecent] = useState([]);
  const [insights, setInsights] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toggling, setToggling] = useState(false);

  const loadDashboard = useCallback(async () => {
    setError('');
    setLoading(true);
    try {
      const [sum, act, rec, ins] = await Promise.all([
        analyticsService.getDashboardSummary(),
        analyticsService.getActiveSession(),
        analyticsService.getRecentActivity(6),
        analyticsService.getInsights(),
      ]);
      setSummary(sum);
      setActiveSession(act);
      setRecent(rec);
      setInsights(ins);
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to load dashboard data.'));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const togglePrimaryCharger = async () => {
    if (!summary?.primary_charger_id) return;
    const nextStatus = summary.primary_charger_status === 'available' ? 'offline' : 'available';
    setToggling(true);
    try {
      await chargerService.updateStatus(summary.primary_charger_id, nextStatus);
      toast.success(`Charger marked ${nextStatus}.`);
      loadDashboard();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setToggling(false);
    }
  };

  if (loading) return <LoadingSpinner label="Loading your power-sharing dashboard..." />;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-emerald-600">
            {summary?.active_role || 'Member'}
          </p>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-0.5">
            Welcome back, {user?.name?.split(' ')[0]}
          </h1>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {summary?.primary_charger_id && summary.primary_charger_status !== 'in_use' && (
            <button
              onClick={togglePrimaryCharger}
              disabled={toggling}
              className={`btn-secondary ${
                summary.primary_charger_status === 'available'
                  ? 'border-emerald-200 text-emerald-700 bg-emerald-50 hover:bg-emerald-100'
                  : ''
              }`}
            >
              <Power className="w-4 h-4" />
              {summary.primary_charger_status === 'available' ? 'Charger Available' : 'Charger Offline'}
            </button>
          )}
          <Link to="/explore" className="btn-primary">
            <MapPin className="w-4 h-4" /> Find Nearby Power
          </Link>
        </div>
      </div>

      <ErrorBanner message={error} onRetry={loadDashboard} />

      {/* Active Session Hero */}
      <ActiveSessionCard session={activeSession} />

      {/* Stat Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="card p-5">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold">
            <span>Battery Rescues</span>
            <BatteryCharging className="w-4 h-4 text-emerald-600" />
          </div>
          <p className="text-3xl font-extrabold text-slate-900 mt-2">{summary?.battery_rescues ?? 0}</p>
          <p className="text-xs text-slate-500 mt-1">Completed lends</p>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold">
            <span>Trust Score</span>
            <Star className="w-4 h-4 text-amber-500 fill-amber-400" />
          </div>
          <p className="text-3xl font-extrabold text-slate-900 mt-2">
            {summary?.total_reviews > 0 ? summary.trust_score.toFixed(1) : 'New'}
          </p>
          <p className="text-xs text-slate-500 mt-1">{summary?.total_reviews ?? 0} verified reviews</p>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold">
            <span>Pending Requests</span>
            <Inbox className="w-4 h-4 text-sky-600" />
          </div>
          <p className="text-3xl font-extrabold text-slate-900 mt-2">
            {(summary?.pending_incoming ?? 0) + (summary?.pending_outgoing ?? 0)}
          </p>
          <p className="text-xs text-slate-500 mt-1">
            {summary?.pending_incoming ?? 0} incoming · {summary?.pending_outgoing ?? 0} outgoing
          </p>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold">
            <span>My Listings</span>
            <Clock className="w-4 h-4 text-slate-500" />
          </div>
          <p className="text-3xl font-extrabold text-slate-900 mt-2">{summary?.total_listings ?? 0}</p>
          <p className="text-xs text-slate-500 mt-1">{summary?.available_listings ?? 0} available now</p>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="card p-5 lg:col-span-7">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900">Weekly Power-Sharing Activity</h2>
            <Link to="/analytics" className="text-xs font-semibold text-emerald-600 hover:underline">
              Full Analytics →
            </Link>
          </div>
          <WeeklyActivityChart data={summary?.weekly_activity || []} />
        </div>

        <div className="card p-5 lg:col-span-5">
          <h2 className="text-base font-bold text-slate-900 mb-4">Connector Usage Breakdown</h2>
          <ConnectorPieChart data={summary?.connector_breakdown || []} />
        </div>
      </div>

      {/* Insights & Recent Sessions */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="card p-5 lg:col-span-5 space-y-3">
          <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-amber-500" /> Personalized Insights
          </h2>
          {insights.map((ins, i) => (
            <div key={i} className="rounded-xl bg-slate-50 border border-slate-100 p-3.5">
              <p className="text-xs font-bold text-emerald-700">{ins.title}</p>
              <p className="text-sm text-slate-600 mt-0.5 leading-snug">{ins.message}</p>
            </div>
          ))}
        </div>

        <div className="card p-5 lg:col-span-7">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900">Recent Sessions</h2>
            <Link to="/requests" className="text-xs font-semibold text-emerald-600 hover:underline inline-flex items-center gap-1">
              View All <ArrowRight className="w-3 h-3" />
            </Link>
          </div>
          {!recent.length ? (
            <p className="text-sm text-slate-500 py-6 text-center">
              No borrowing or lending activity yet. Start on the Explore map!
            </p>
          ) : (
            <div className="divide-y divide-slate-100">
              {recent.map((r) => (
                <div key={r.id} className="py-3 flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-slate-900 truncate">{r.charger?.title}</p>
                    <p className="text-xs text-slate-500 capitalize">
                      {r.viewer_role} · {formatDateTime(r.updated_at)}
                    </p>
                  </div>
                  <StatusBadge status={r.status} />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
