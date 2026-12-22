import { Link } from 'react-router-dom';
import {
  MapPin,
  SlidersHorizontal,
  KeyRound,
  Star,
  ArrowRight,
  ShieldCheck,
  BatteryCharging,
  Zap,
  Users,
} from 'lucide-react';
import { PublicNavbar, Footer } from '../../components/layout/PublicLayout';

const FEATURES = [
  {
    icon: MapPin,
    title: 'Live Nearby Map',
    desc: 'Discover verified individuals, cafes, libraries, and shops lending chargers around you on OpenStreetMap.',
  },
  {
    icon: SlidersHorizontal,
    title: 'Fast Connector Filters',
    desc: 'Filter instantly by USB-C, Lightning, MagSafe, Laptop PD wattage, radius, and free or deposit terms.',
  },
  {
    icon: KeyRound,
    title: 'Handover PIN Verification',
    desc: '4-digit Pickup and Return PINs confirm every handover and automatically sync availability in real time.',
  },
  {
    icon: Star,
    title: 'Trust Ratings',
    desc: 'Mutual 1–5 star ratings and verified tags build a dependable community power-sharing network.',
  },
];

const STEPS = [
  { step: '01', title: 'Locate', desc: 'Open the live map, use GPS or search an area, and spot nearby power banks or adapters.' },
  { step: '02', title: 'Request', desc: 'Choose your connector and duration, then send a borrow request to the lender or venue.' },
  { step: '03', title: 'Verify PIN & Charge', desc: 'Meeting details unlock upon approval. Confirm pickup with your 4-digit PIN and power up.' },
  { step: '04', title: 'Return & Rate', desc: 'Hand the charger back with a Return PIN and leave a mutual rating to grow trust scores.' },
];

export function LandingPage() {
  return (
    <div className="min-h-screen flex flex-col bg-[#F8FAFC]">
      <PublicNavbar />

      {/* Hero */}
      <section className="relative overflow-hidden bg-gradient-to-br from-slate-900 via-slate-900 to-emerald-950 text-white">
        <div className="absolute inset-0 opacity-20 pointer-events-none bg-[radial-gradient(circle_at_70%_20%,#10B981,transparent_45%)]" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 sm:py-28 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7 space-y-6">
            <span className="inline-flex items-center gap-2 rounded-full bg-emerald-500/15 border border-emerald-400/30 px-3.5 py-1 text-xs font-semibold text-emerald-300">
              <Zap className="w-3.5 h-3.5" fill="currentColor" /> Smart Peer-to-Peer & Venue Power Sharing
            </span>
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-[1.08]">
              Find nearby chargers & power banks in <span className="text-emerald-400">seconds</span>.
            </h1>
            <p className="text-base sm:text-lg text-slate-300 max-w-2xl leading-relaxed">
              Running on 5% battery? RechargeMe connects you with nearby verified students, cafes,
              shops, and community hubs ready to lend fast chargers—safely verified with handover PINs.
            </p>
            <div className="flex flex-wrap items-center gap-3 pt-2">
              <Link to="/register" className="btn-primary !px-6 !py-3 !text-base">
                Join Free <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/explore"
                className="inline-flex items-center justify-center gap-2 rounded-xl border border-white/20 bg-white/10 hover:bg-white/15 px-6 py-3 text-base font-semibold text-white transition"
              >
                <MapPin className="w-4 h-4" /> Explore Live Map
              </Link>
            </div>
            <div className="flex flex-wrap items-center gap-6 pt-4 text-xs text-slate-300">
              <span className="inline-flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-emerald-400" /> Approximate public map pins
              </span>
              <span className="inline-flex items-center gap-1.5">
                <KeyRound className="w-4 h-4 text-emerald-400" /> PIN-verified handovers
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Users className="w-4 h-4 text-emerald-400" /> Web + Mobile ready API
              </span>
            </div>
          </div>

          {/* Visual Preview Card */}
          <div className="lg:col-span-5">
            <div className="rounded-3xl bg-white/5 border border-white/10 backdrop-blur-md p-6 space-y-4 shadow-elevated">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-emerald-300">Live Sharing Flow</span>
                <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-400">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" /> Online
                </span>
              </div>
              <div className="rounded-2xl bg-slate-800/80 border border-slate-700 p-4 space-y-2.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2.5">
                    <div className="w-10 h-10 rounded-xl bg-emerald-500/20 text-emerald-400 flex items-center justify-center">
                      <BatteryCharging className="w-5 h-5" />
                    </div>
                    <div>
                      <p className="font-bold text-sm text-white">65W USB-C Power Bank</p>
                      <p className="text-xs text-slate-400">Central Library · 4 min walk</p>
                    </div>
                  </div>
                  <span className="rounded-full bg-emerald-500/20 text-emerald-300 px-2.5 py-0.5 text-xs font-semibold">
                    Free
                  </span>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3 text-center">
                <div className="rounded-2xl bg-slate-800/60 border border-slate-700 p-4">
                  <p className="text-[11px] uppercase tracking-wider text-slate-400 font-semibold">Pickup PIN</p>
                  <p className="font-mono text-2xl font-extrabold text-emerald-400 tracking-[0.2em] mt-1">••••</p>
                </div>
                <div className="rounded-2xl bg-slate-800/60 border border-slate-700 p-4">
                  <p className="text-[11px] uppercase tracking-wider text-slate-400 font-semibold">Privacy</p>
                  <p className="text-sm font-bold text-white mt-2">Post-Approval Unlock</p>
                </div>
              </div>
              <p className="text-xs text-slate-400 text-center">
                Shared FastAPI + MongoDB Atlas backend powers both web and future mobile apps.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Benefits Strip */}
      <section className="bg-white border-b border-slate-200/70">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 grid grid-cols-1 md:grid-cols-3 gap-8">
          <div>
            <h3 className="font-bold text-slate-900">No more emergency charger purchases</h3>
            <p className="text-sm text-slate-600 mt-1">
              Borrow the exact cable or PD brick you need nearby instead of buying disposable cables.
            </p>
          </div>
          <div>
            <h3 className="font-bold text-slate-900">Built for campuses, cafes & cities</h3>
            <p className="text-sm text-slate-600 mt-1">
              Verified partner cafes, libraries, and shops can publish free or deposit-based charging stations.
            </p>
          </div>
          <div>
            <h3 className="font-bold text-slate-900">Privacy-first by architecture</h3>
            <p className="text-sm text-slate-600 mt-1">
              Public maps display approximate area pins only. Exact instructions and phones stay hidden until approved.
            </p>
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <span className="text-xs font-bold uppercase tracking-wider text-emerald-600">Platform Features</span>
          <h2 className="text-3xl font-extrabold text-slate-900 mt-2">Everything you need for safe power sharing</h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {FEATURES.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="card p-6 hover:shadow-elevated transition">
              <div className="w-11 h-11 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center mb-4">
                <Icon className="w-5 h-5" />
              </div>
              <h3 className="font-bold text-slate-900 text-base">{title}</h3>
              <p className="text-sm text-slate-600 mt-2 leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="bg-slate-900 text-white py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-14">
            <span className="text-xs font-bold uppercase tracking-wider text-emerald-400">How It Works</span>
            <h2 className="text-3xl font-extrabold mt-2">From 5% to recharged in four simple steps</h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {STEPS.map(({ step, title, desc }) => (
              <div key={step} className="rounded-2xl bg-slate-800/70 border border-slate-700 p-6">
                <span className="font-mono text-2xl font-extrabold text-emerald-400">{step}</span>
                <h3 className="text-lg font-bold mt-3">{title}</h3>
                <p className="text-sm text-slate-300 mt-2 leading-relaxed">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="rounded-3xl bg-gradient-to-r from-emerald-500 to-teal-600 text-white p-10 sm:p-14 flex flex-col md:flex-row items-center justify-between gap-6 shadow-elevated">
          <div className="max-w-xl">
            <h2 className="text-2xl sm:text-3xl font-extrabold">Ready to rescue batteries or stay powered up?</h2>
            <p className="text-emerald-50 mt-2">
              Create your RechargeMe account in seconds to discover nearby power or list your spare chargers.
            </p>
          </div>
          <div className="flex flex-wrap gap-3 shrink-0">
            <Link to="/register" className="rounded-xl bg-white text-emerald-700 hover:bg-emerald-50 font-bold px-6 py-3 text-sm transition">
              Create Free Account
            </Link>
            <Link to="/login" className="rounded-xl border border-white/40 hover:bg-white/10 font-bold px-6 py-3 text-sm transition">
              Sign In
            </Link>
          </div>
        </div>
      </section>

      <Footer />
    </div>
  );
}
