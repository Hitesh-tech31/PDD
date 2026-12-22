import { useEffect, useState } from 'react';
import { Star, Shield, Save, Upload } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { userService } from '../../services/userService';
import { reviewService } from '../../services/reviewService';
import { ReviewList } from '../../components/reviews/ReviewList';
import { LoadingSpinner } from '../../components/common/UIComponents';
import { VENUE_TYPES, labelFor } from '../../utils/constants';
import { extractErrorMessage } from '../../utils/formatters';

export function ProfilePage() {
  const { user, updateUser } = useAuth();
  const toast = useToast();

  const [form, setForm] = useState({
    name: user?.name || '',
    phone: user?.phone || '',
    bio: user?.bio || '',
    default_area: user?.default_area || '',
    venue_type: user?.venue_type || 'individual',
    profile_image: user?.profile_image || '',
  });
  const [saving, setSaving] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [reviewData, setReviewData] = useState(null);
  const [loadingReviews, setLoadingReviews] = useState(true);

  useEffect(() => {
    if (!user?.id) return;
    setLoadingReviews(true);
    reviewService
      .getForUser(user.id)
      .then((d) => setReviewData(d))
      .catch(() => {})
      .finally(() => setLoadingReviews(false));
  }, [user?.id]);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const updated = await userService.updateProfile({
        ...form,
        phone: form.phone.trim() || null,
        bio: form.bio.trim() || null,
        default_area: form.default_area.trim() || null,
        profile_image: form.profile_image.trim() || null,
      });
      updateUser(updated);
      toast.success('Profile updated.');
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleAvatarUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const res = await userService.uploadAvatar(file);
      setForm((prev) => ({ ...prev, profile_image: res.url }));
      updateUser({ ...user, profile_image: res.url });
      toast.success('Avatar uploaded!');
    } catch (err) {
      toast.error(extractErrorMessage(err, 'Avatar upload failed. Paste an image URL instead.'));
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">Profile & Trust</h1>
        <p className="text-sm text-slate-500 mt-1">Manage your public lender identity and view community reviews.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <form onSubmit={handleSave} className="card p-6 lg:col-span-7 space-y-4">
          <div className="flex items-center gap-4 pb-4 border-b border-slate-100">
            <div className="w-16 h-16 rounded-2xl bg-emerald-100 text-emerald-700 font-bold text-2xl flex items-center justify-center overflow-hidden shrink-0">
              {form.profile_image ? (
                <img src={form.profile_image} alt={form.name} className="w-full h-full object-cover" />
              ) : (
                user?.name?.[0]?.toUpperCase() || 'U'
              )}
            </div>
            <div className="space-y-1">
              <div className="flex items-center gap-2 flex-wrap">
                <h2 className="text-lg font-bold text-slate-900">{user?.name}</h2>
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 text-emerald-700 px-2.5 py-0.5 text-xs font-semibold">
                  <Shield className="w-3 h-3" /> {labelFor(VENUE_TYPES, user?.venue_type)}
                </span>
              </div>
              <label className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-600 cursor-pointer hover:underline">
                <Upload className="w-3.5 h-3.5" /> {uploading ? 'Uploading...' : 'Upload Avatar'}
                <input type="file" accept="image/*" className="hidden" onChange={handleAvatarUpload} disabled={uploading} />
              </label>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Display Name</label>
              <input
                required
                className="input-field"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Venue / Account Type</label>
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

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Phone Number (Private)</label>
              <input
                className="input-field"
                placeholder="Only shared if enabled in Settings"
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Default Area</label>
              <input
                className="input-field"
                placeholder="e.g., Campus Library"
                value={form.default_area}
                onChange={(e) => setForm({ ...form, default_area: e.target.value })}
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">Avatar URL</label>
            <input
              className="input-field"
              placeholder="https://..."
              value={form.profile_image}
              onChange={(e) => setForm({ ...form, profile_image: e.target.value })}
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">Bio</label>
            <textarea
              rows={3}
              className="input-field"
              placeholder="Tell neighbors when you're usually available to share power..."
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
              maxLength={400}
            />
          </div>

          <div className="flex justify-end pt-2">
            <button type="submit" className="btn-primary" disabled={saving}>
              <Save className="w-4 h-4" />
              {saving ? 'Saving...' : 'Save Profile'}
            </button>
          </div>
        </form>

        <div className="lg:col-span-5 space-y-5">
          <div className="card p-6 bg-gradient-to-br from-slate-900 to-slate-800 text-white border-0">
            <p className="text-xs font-semibold uppercase tracking-wider text-emerald-300">Community Trust Score</p>
            <div className="flex items-end gap-3 mt-2">
              <span className="text-4xl font-extrabold">
                {reviewData?.total_reviews > 0 ? reviewData.trust_score.toFixed(1) : 'New'}
              </span>
              <span className="inline-flex items-center gap-1 text-amber-400 text-sm pb-1">
                <Star className="w-4 h-4 fill-amber-400" /> {reviewData?.total_reviews ?? 0} reviews
              </span>
            </div>
            {reviewData?.top_tags?.length > 0 && (
              <div className="flex flex-wrap gap-1.5 mt-4">
                {reviewData.top_tags.slice(0, 4).map((t) => (
                  <span key={t.tag} className="rounded-full bg-white/10 px-2.5 py-0.5 text-xs font-medium text-emerald-200">
                    {t.tag} ({t.count})
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="card p-5 space-y-3">
            <h3 className="text-base font-bold text-slate-900">Received Reviews</h3>
            {loadingReviews ? <LoadingSpinner label="Loading reviews..." /> : <ReviewList reviews={reviewData?.reviews || []} />}
          </div>
        </div>
      </div>
    </div>
  );
}
