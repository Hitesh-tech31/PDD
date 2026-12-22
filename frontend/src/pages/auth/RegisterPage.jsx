import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { UserPlus } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { Logo } from '../../components/common/UIComponents';
import { VENUE_TYPES } from '../../utils/constants';
import { extractErrorMessage } from '../../utils/formatters';

export function RegisterPage() {
  const { register } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
    phone: '',
    default_area: '',
    venue_type: 'individual',
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await register({
        ...form,
        phone: form.phone.trim() || undefined,
        default_area: form.default_area.trim() || undefined,
      });
      toast.success('Account created! Welcome to RechargeMe.');
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-[#F8FAFC] via-emerald-50/40 to-slate-100 p-4 py-10">
      <div className="w-full max-w-lg space-y-6">
        <div className="text-center">
          <Link to="/" className="inline-block">
            <Logo />
          </Link>
          <h1 className="text-2xl font-extrabold text-slate-900 mt-5">Create your RechargeMe account</h1>
          <p className="text-sm text-slate-500 mt-1">Borrow power or share spare chargers with your community</p>
        </div>

        <form onSubmit={handleSubmit} className="card p-6 sm:p-8 space-y-4">
          {error && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700">
              {error}
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Full Name / Venue *</label>
              <input
                required
                minLength={2}
                className="input-field"
                placeholder="Alex Rivera"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Account Type</label>
              <select
                className="input-field"
                value={form.venue_type}
                onChange={(e) => setForm({ ...form, venue_type: e.target.value })}
              >
                {VENUE_TYPES.map((v) => (
                  <option key={v.value} value={v.value}>{v.label}</option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">Email Address *</label>
            <input
              type="email"
              required
              autoComplete="email"
              className="input-field"
              placeholder="alex@campus.edu"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Password * <span className="text-slate-400 font-normal">(8+ chars, letters & numbers)</span>
            </label>
            <input
              type="password"
              required
              minLength={8}
              autoComplete="new-password"
              className="input-field"
              placeholder="Create a strong password"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Phone (Optional)</label>
              <input
                className="input-field"
                placeholder="Hidden until approval"
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Campus / City Area</label>
              <input
                className="input-field"
                placeholder="e.g., Central Library Area"
                value={form.default_area}
                onChange={(e) => setForm({ ...form, default_area: e.target.value })}
              />
            </div>
          </div>

          <button type="submit" className="btn-primary w-full !py-3 mt-2" disabled={submitting}>
            <UserPlus className="w-4 h-4" />
            {submitting ? 'Creating account...' : 'Create Account'}
          </button>

          <p className="text-center text-sm text-slate-500 pt-2">
            Already have an account?{' '}
            <Link to="/login" className="font-semibold text-emerald-600 hover:underline">
              Sign in
            </Link>
          </p>
        </form>
      </div>
    </div>
  );
}
