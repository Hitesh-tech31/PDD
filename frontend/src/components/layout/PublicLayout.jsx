import { Link } from 'react-router-dom';
import { Logo } from '../common/UIComponents';
import { useAuth } from '../../context/AuthContext';

export function PublicNavbar() {
  const { isAuthenticated } = useAuth();
  return (
    <header className="sticky top-0 z-40 bg-white/85 backdrop-blur-md border-b border-slate-200/70">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        <Link to="/">
          <Logo />
        </Link>
        <nav className="hidden md:flex items-center gap-7 text-sm font-medium text-slate-600">
          <a href="#features" className="hover:text-slate-900 transition">Features</a>
          <a href="#how-it-works" className="hover:text-slate-900 transition">How It Works</a>
          <Link to="/explore" className="hover:text-slate-900 transition">Explore Map</Link>
        </nav>
        <div className="flex items-center gap-2.5">
          {isAuthenticated ? (
            <Link to="/dashboard" className="btn-primary">
              Go to Dashboard
            </Link>
          ) : (
            <>
              <Link to="/login" className="btn-secondary hidden sm:inline-flex">
                Sign In
              </Link>
              <Link to="/register" className="btn-primary">
                Get Started
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="bg-slate-900 text-slate-300 border-t border-slate-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 grid grid-cols-1 md:grid-cols-4 gap-8">
        <div className="md:col-span-2 space-y-3">
          <Logo dark />
          <p className="text-sm text-slate-400 max-w-md leading-relaxed">
            Smart peer-to-peer and partner venue power sharing. Discover nearby verified chargers,
            hand over safely with a 4-digit PIN, and keep the community connected.
          </p>
        </div>
        <div>
          <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">Platform</h4>
          <ul className="space-y-2 text-sm">
            <li><Link to="/explore" className="hover:text-white transition">Nearby Map</Link></li>
            <li><Link to="/register" className="hover:text-white transition">List a Charger</Link></li>
            <li><Link to="/login" className="hover:text-white transition">Sign In</Link></li>
          </ul>
        </div>
        <div>
          <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">Safety & Privacy</h4>
          <ul className="space-y-2 text-sm text-slate-400">
            <li>Approximate public map pins</li>
            <li>Meeting details shared post-approval</li>
            <li>4-digit handover & return PINs</li>
          </ul>
        </div>
      </div>
      <div className="border-t border-slate-800 py-4 text-center text-xs text-slate-500">
        © {new Date().getFullYear()} RechargeMe — Smart Power Sharing Platform.
      </div>
    </footer>
  );
}
