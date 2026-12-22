import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bell, Shield, Lock, Download, Trash2 } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { userService } from '../../services/userService';
import { ConfirmModal } from '../../components/common/Modal';
import { extractErrorMessage } from '../../utils/formatters';

export function SettingsPage() {
  const { user, updateUser, logout } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  const [prefs, setPrefs] = useState({
    email_notifications: user?.preferences?.email_notifications ?? true,
    in_app_notifications: user?.preferences?.in_app_notifications ?? true,
    request_alerts: user?.preferences?.request_alerts ?? true,
    return_reminders: user?.preferences?.return_reminders ?? true,
    privacy_radius_meters: user?.preferences?.privacy_radius_meters ?? 250,
    show_phone_after_approval: user?.preferences?.show_phone_after_approval ?? false,
  });
  const [savingPrefs, setSavingPrefs] = useState(false);

  const [pwForm, setPwForm] = useState({ current: '', next: '', confirm: '' });
  const [savingPw, setSavingPw] = useState(false);

  const [deleteOpen, setDeleteOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const savePreferences = async (e) => {
    e.preventDefault();
    setSavingPrefs(true);
    try {
      const updated = await userService.updateProfile({
        preferences: {
          ...prefs,
          privacy_radius_meters: Number(prefs.privacy_radius_meters),
        },
      });
      updateUser(updated);
      toast.success('Preferences saved.');
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSavingPrefs(false);
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    if (pwForm.next !== pwForm.confirm) {
      toast.error('New passwords do not match.');
      return;
    }
    setSavingPw(true);
    try {
      await userService.changePassword(pwForm.current, pwForm.next);
      toast.success('Password updated! Please sign in again.');
      setPwForm({ current: '', next: '', confirm: '' });
      await logout();
      navigate('/login');
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSavingPw(false);
    }
  };

  const handleExport = async () => {
    try {
      const data = await userService.exportData();
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `rechargeme-export-${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      URL.revokeObjectURL(url);
      toast.success('Personal data exported as JSON.');
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleDeleteAccount = async () => {
    setDeleting(true);
    try {
      await userService.deleteAccount();
      toast.success('Account deleted.');
      await logout();
      navigate('/');
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">Settings & Privacy</h1>
        <p className="text-sm text-slate-500 mt-1">Control notifications, map privacy radius, security, and your data.</p>
      </div>

      {/* Notifications & Privacy */}
      <form onSubmit={savePreferences} className="card p-6 space-y-5">
        <div className="space-y-3">
          <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Bell className="w-4 h-4 text-emerald-600" /> Notifications
          </h2>
          {[
            ['email_notifications', 'Email alerts for borrow requests and approvals'],
            ['in_app_notifications', 'In-app session alerts'],
            ['request_alerts', 'Instant incoming request notifications'],
            ['return_reminders', 'Return reminder alerts for active sessions'],
          ].map(([key, label]) => (
            <label key={key} className="flex items-center gap-3 text-sm text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={prefs[key]}
                onChange={(e) => setPrefs({ ...prefs, [key]: e.target.checked })}
                className="w-4 h-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
              />
              {label}
            </label>
          ))}
        </div>

        <div className="space-y-4 pt-4 border-t border-slate-100">
          <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Shield className="w-4 h-4 text-emerald-600" /> Location & Contact Privacy
          </h2>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Approximate Public Map Radius: <strong>{prefs.privacy_radius_meters}m</strong>
            </label>
            <input
              type="range"
              min={100}
              max={1000}
              step={50}
              value={prefs.privacy_radius_meters}
              onChange={(e) => setPrefs({ ...prefs, privacy_radius_meters: Number(e.target.value) })}
              className="w-full accent-emerald-500"
            />
            <p className="text-xs text-slate-500 mt-1">
              Public map pins are deterministically offset within this radius until you approve a request.
            </p>
          </div>
          <label className="flex items-center gap-3 text-sm text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={prefs.show_phone_after_approval}
              onChange={(e) => setPrefs({ ...prefs, show_phone_after_approval: e.target.checked })}
              className="w-4 h-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
            />
            Share my phone number with the other participant after approval
          </label>
        </div>

        <div className="flex justify-end">
          <button type="submit" className="btn-primary" disabled={savingPrefs}>
            {savingPrefs ? 'Saving...' : 'Save Preferences'}
          </button>
        </div>
      </form>

      {/* Change Password */}
      <form onSubmit={handleChangePassword} className="card p-6 space-y-4">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <Lock className="w-4 h-4 text-emerald-600" /> Change Password
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <input
            type="password"
            required
            placeholder="Current password"
            className="input-field"
            value={pwForm.current}
            onChange={(e) => setPwForm({ ...pwForm, current: e.target.value })}
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="New password"
            className="input-field"
            value={pwForm.next}
            onChange={(e) => setPwForm({ ...pwForm, next: e.target.value })}
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="Confirm new password"
            className="input-field"
            value={pwForm.confirm}
            onChange={(e) => setPwForm({ ...pwForm, confirm: e.target.value })}
          />
        </div>
        <div className="flex justify-end">
          <button type="submit" className="btn-secondary" disabled={savingPw}>
            {savingPw ? 'Updating...' : 'Update Password'}
          </button>
        </div>
      </form>

      {/* Data Export & Delete Account */}
      <div className="card p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h3 className="text-sm font-bold text-slate-900">Export Personal Data</h3>
            <p className="text-xs text-slate-500">Download your profile, listings, requests, and reviews as JSON.</p>
          </div>
          <button onClick={handleExport} className="btn-secondary">
            <Download className="w-4 h-4" /> Export JSON
          </button>
        </div>

        <div className="pt-4 border-t border-slate-100 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h3 className="text-sm font-bold text-rose-700">Delete Account</h3>
            <p className="text-xs text-slate-500">Permanently removes your account and listed chargers.</p>
          </div>
          <button onClick={() => setDeleteOpen(true)} className="btn-danger">
            <Trash2 className="w-4 h-4" /> Delete Account
          </button>
        </div>
      </div>

      <ConfirmModal
        open={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        onConfirm={handleDeleteAccount}
        title="Delete Your Account?"
        message="This action is permanent and removes your profile, charger listings, and active login tokens."
        confirmLabel="Yes, Delete Account"
        danger
        loading={deleting}
      />
    </div>
  );
}
